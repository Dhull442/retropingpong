# Pong Game - Step-by-Step Implementation Guide

## Phase 1: Project Setup and Environment Configuration

### Step 1.1: Create Project Structure
- [ ] Create root project directory structure:
  ```
  /pingpong
    /backend
    /frontend
    problemstatement.md
    implementation.md
  ```

### Step 1.2: Backend Setup
- [ ] Navigate to `/backend` directory
- [ ] Create `requirements.txt` with dependencies:
  ```
  fastapi==0.104.1
  uvicorn[standard]==0.24.0
  websockets==12.0
  ```
- [ ] Create virtual environment: `python -m venv venv`
- [ ] Activate virtual environment: `source venv/bin/activate` (macOS/Linux)
- [ ] Install dependencies: `pip install -r requirements.txt`

### Step 1.3: Frontend Setup
- [ ] Navigate to `/frontend` directory
- [ ] Initialize Next.js project: `npx create-next-app@latest . --typescript --tailwind --app --no-src-dir`
- [ ] Verify `package.json` includes:
  - next (^14.x)
  - react (^18.x)
  - react-dom (^18.x)
  - tailwindcss (^3.x)
- [ ] Install dependencies: `npm install`

---

## Phase 2: Backend Core Implementation

### Step 2.1: Create Game State Management (`backend/game.py`)
- [ ] Define game constants:
  - Canvas dimensions (800x600)
  - Paddle dimensions (10x100)
  - Ball size (10x10)
  - Ball speed (5-7 px/frame)
  - Paddle speed (8 px/frame)
  - Frame rate (60 FPS)

- [ ] Create `GameState` class with attributes:
  - `ball_x`, `ball_y` (float)
  - `ball_vx`, `ball_vy` (float)
  - `player1_y`, `player2_y` (float)
  - `player1_score`, `player2_score` (int)
  - `target_score` (int)
  - `status` (str: "waiting", "playing", "finished")
  - `winner` (int or None)
  - `player1_moving`, `player2_moving` (str: "up", "down", "stop")

- [ ] Add `GameState` methods:
  - `reset_ball()` - Reset ball to center with random direction
  - `reset_game()` - Reset entire game state (scores, positions)
  - `to_dict()` - Serialize state to dictionary for JSON transmission

### Step 2.2: Create Game Engine (`backend/game.py`)
- [ ] Create `GameEngine` class with:
  - `game_state: GameState`
  - `connected_clients: dict` (player_id -> WebSocket)
  - `game_loop_task: asyncio.Task`

- [ ] Implement `update_game_state()` method:
  - Update paddle positions based on movement commands
  - Clamp paddles to canvas boundaries
  - Update ball position (x += vx, y += vy)
  - Check top/bottom wall collisions (invert vy)
  - Check paddle collisions:
    - Detect if ball hits player 1 paddle (left side)
    - Detect if ball hits player 2 paddle (right side)
    - Invert vx on paddle hit
    - Adjust vy based on hit position on paddle
  - Check scoring conditions:
    - If ball.x < 0: player 2 scores, reset ball
    - If ball.x > canvas_width: player 1 scores, reset ball
  - Check win condition:
    - If any player reaches target_score, set status to "finished"

- [ ] Implement `game_loop()` async method:
  - Run infinite loop at 60 FPS (sleep 1/60 seconds)
  - Call `update_game_state()` each frame
  - Broadcast state to all connected clients
  - Only run when status is "playing"

- [ ] Implement connection management methods:
  - `connect_player(player_id, websocket)` - Add player to connected_clients
  - `disconnect_player(player_id)` - Remove player from connected_clients
  - `broadcast_state()` - Send current game state to all connected clients

- [ ] Implement command handlers:
  - `handle_paddle_move(player_id, direction)` - Update player movement state
  - `handle_set_target_score(score)` - Set target score and start game
  - `handle_new_game()` - Reset game and request new target score

### Step 2.3: Create FastAPI Application (`backend/main.py`)
- [ ] Initialize FastAPI app with CORS middleware:
  ```python
  from fastapi import FastAPI
  from fastapi.middleware.cors import CORSMiddleware
  ```
  - Allow origins: ["http://localhost:3000"]
  - Allow credentials: True
  - Allow methods: ["*"]
  - Allow headers: ["*"]

- [ ] Create global `GameEngine` instance

- [ ] Implement WebSocket endpoint `/ws/{player_id}`:
  - Accept WebSocket connection
  - Validate player_id (must be 1 or 2)
  - Check if player slot is available
  - Register player with GameEngine
  - If both players connected and no target score, request from player 1
  - Listen for incoming messages in loop:
    - Parse JSON messages
    - Route to appropriate handler based on message type
  - Handle disconnection gracefully
  - Remove player from GameEngine on disconnect

- [ ] Implement message routing:
  - "paddle_move" → `game_engine.handle_paddle_move()`
  - "set_target_score" → `game_engine.handle_set_target_score()`
  - "new_game" → `game_engine.handle_new_game()`

- [ ] Start game loop when both players are connected

---

## Phase 3: Frontend Core Implementation

### Step 3.1: Setup Retro Styling

#### `frontend/app/globals.css`
- [ ] Import Press Start 2P font from Google Fonts:
  ```css
  @import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');
  ```
- [ ] Add custom CSS variables for retro theme:
  - Background color (black or dark gray)
  - Foreground color (white or green)
- [ ] Add optional CRT screen effects:
  - Scanlines overlay
  - Screen glow
  - Slight curvature effect

#### `frontend/tailwind.config.ts`
- [ ] Extend theme with custom colors:
  - retro-bg: '#000000'
  - retro-fg: '#FFFFFF'
  - retro-accent: '#00FF00' (optional green tint)
- [ ] Add Press Start 2P to font family

### Step 3.2: Create WebSocket Hook (`frontend/app/hooks/useWebSocket.ts`)
- [ ] Create custom React hook `useWebSocket(playerId: number)`
- [ ] State management:
  - `gameState` - Current game state from server
  - `connected` - Connection status
  - `error` - Error messages

- [ ] Implement WebSocket connection:
  - Connect to `ws://localhost:8000/ws/{playerId}`
  - Handle connection open event
  - Handle incoming messages:
    - Parse JSON
    - Update gameState
    - Handle "request_target_score" message
  - Handle connection close/error events
  - Implement reconnection logic (retry after 3 seconds)

- [ ] Implement `sendMessage(message)` function:
  - Check if connected
  - Send JSON stringified message

- [ ] Return: `{ gameState, connected, error, sendMessage }`

### Step 3.3: Create Game Canvas Component (`frontend/app/components/GameCanvas.tsx`)
- [ ] Create React component accepting props:
  - `gameState` - Current game state
  - `width` - Canvas width (800)
  - `height` - Canvas height (600)

- [ ] Use `useRef` for canvas element
- [ ] Use `useEffect` to draw on canvas when gameState changes

- [ ] Implement `draw()` function:
  - Clear canvas (fill with black)
  - Draw center dashed line (white, vertical, x = canvas_width/2)
  - Draw player 1 paddle (white rectangle, left side)
  - Draw player 2 paddle (white rectangle, right side)
  - Draw ball (white square/circle)
  - Draw scores at top:
    - Player 1 score (left side)
    - Player 2 score (right side)
    - Use Press Start 2P font

- [ ] Style canvas with retro border/glow effect

### Step 3.4: Create Game Controls Component (`frontend/app/components/GameControls.tsx`)
- [ ] Create React component accepting props:
  - `playerId` - Current player ID
  - `sendMessage` - Function to send WebSocket messages

- [ ] Track key states using `useRef` or state:
  - For Player 1: W, S keys
  - For Player 2: ArrowUp, ArrowDown keys

- [ ] Implement keyboard event listeners:
  - `keydown` event:
    - Check if key matches player's controls
    - Send "paddle_move" message with direction "up" or "down"
  - `keyup` event:
    - Check if key matches player's controls
    - Send "paddle_move" message with direction "stop"

- [ ] Add event listeners in `useEffect` with cleanup
- [ ] Display controls instruction for current player

### Step 3.5: Create Main Game Page (`frontend/app/page.tsx`)
- [ ] Get player ID from URL query parameter: `?player=1` or `?player=2`
- [ ] Use `useWebSocket` hook with player ID
- [ ] Create state for modals:
  - `showTargetScoreModal` - For player 1 to set target score
  - `targetScoreInput` - Input value for target score

- [ ] Render different UI based on game status:

  **Status: "waiting"**
  - Show "Waiting for players..." message
  - If player 1 and `showTargetScoreModal`, show modal:
    - Input field for target score (default: 5)
    - Preset buttons (5, 10, 15 points)
    - Submit button to send "set_target_score" message

  **Status: "playing"**
  - Render `<GameCanvas>` with current gameState
  - Render `<GameControls>` for current player
  - Show connection status indicator

  **Status: "finished"**
  - Show winner message: "Player X Wins!"
  - Show final scores
  - Show "New Game" button:
    - Sends "new_game" message to server
    - Resets to waiting state

- [ ] Add retro styling:
  - Center layout
  - Black background
  - White text with Press Start 2P font
  - Pixelated aesthetic

### Step 3.6: Update Layout (`frontend/app/layout.tsx`)
- [ ] Set page title: "Retro Pong Game"
- [ ] Apply global retro styling
- [ ] Ensure Press Start 2P font is loaded

---

## Phase 4: Integration and Communication Protocol

### Step 4.1: Implement Client-to-Server Messages
- [ ] Test "paddle_move" message:
  - Format: `{"type": "paddle_move", "player": 1, "direction": "up"}`
  - Verify backend receives and processes correctly
  - Verify paddle moves in game state

- [ ] Test "set_target_score" message:
  - Format: `{"type": "set_target_score", "score": 5}`
  - Verify backend sets target score and starts game
  - Verify game status changes to "playing"

- [ ] Test "new_game" message:
  - Format: `{"type": "new_game"}`
  - Verify backend resets game state
  - Verify player 1 receives target score request

### Step 4.2: Implement Server-to-Client Messages
- [ ] Test "game_state" broadcast:
  - Verify both clients receive updates at 60 FPS
  - Verify state includes all necessary fields
  - Verify rendering updates smoothly

- [ ] Test "request_target_score" message:
  - Verify only player 1 receives this message
  - Verify modal appears for player 1
  - Verify player 2 sees waiting message

### Step 4.3: Verify Real-time Synchronization
- [ ] Open two browser tabs
- [ ] Connect as player 1 and player 2
- [ ] Verify both see the same game state
- [ ] Move paddle in one tab, verify it updates in other tab
- [ ] Verify ball movement is synchronized
- [ ] Verify scores update simultaneously

---

## Phase 5: Game Logic Refinement

### Step 5.1: Fine-tune Physics
- [ ] Test ball bouncing off top/bottom walls
- [ ] Test ball bouncing off paddles
- [ ] Adjust paddle collision detection for accuracy
- [ ] Add variation to ball angle based on paddle hit position
- [ ] Optional: Increase ball speed slightly after each paddle hit

### Step 5.2: Test Scoring System
- [ ] Test ball going out of bounds on left (player 2 scores)
- [ ] Test ball going out of bounds on right (player 1 scores)
- [ ] Verify ball resets to center after scoring
- [ ] Verify scores update correctly
- [ ] Test win condition when target score is reached

### Step 5.3: Test Game Flow
- [ ] Test initial connection and player assignment
- [ ] Test target score selection by player 1
- [ ] Test game start after target score is set
- [ ] Test full game until one player wins
- [ ] Test "New Game" button functionality
- [ ] Test reconnection after disconnect

---

## Phase 6: Polish and User Experience

### Step 6.1: Enhance Visual Design
- [ ] Add retro color scheme (monochrome or green tint)
- [ ] Add scanline effect for CRT feel (optional)
- [ ] Add glow effect to paddles and ball (optional)
- [ ] Ensure all text uses Press Start 2P font
- [ ] Add smooth transitions for modals

### Step 6.2: Add User Feedback
- [ ] Show connection status indicator
- [ ] Show "Waiting for opponent..." when only one player connected
- [ ] Show player number indicator (You are Player 1/2)
- [ ] Add visual feedback when paddle moves
- [ ] Display control instructions on screen

### Step 6.3: Error Handling
- [ ] Handle WebSocket connection failures gracefully
- [ ] Show error message if player slot is taken
- [ ] Handle invalid player ID in URL
- [ ] Add reconnection logic with user notification
- [ ] Handle server disconnection during game

### Step 6.4: Optional Enhancements
- [ ] Add sound effects (beep on paddle hit, score)
- [ ] Add ball trail effect
- [ ] Add particle effects on scoring
- [ ] Add countdown before game starts (3, 2, 1, GO!)
- [ ] Add game statistics (longest rally, fastest goal)

---

## Phase 7: Testing and Validation

### Step 7.1: Functional Testing
- [ ] Test with two players in separate browser tabs
- [ ] Test all keyboard controls (WASD and Arrow keys)
- [ ] Test target score selection (5, 10, 15 points)
- [ ] Test complete game from start to finish
- [ ] Test "New Game" functionality multiple times
- [ ] Test edge cases:
  - Player disconnects mid-game
  - Player reconnects
  - Rapid paddle movements
  - Ball hitting corner of paddle

### Step 7.2: Performance Testing
- [ ] Verify game runs at stable 60 FPS
- [ ] Check WebSocket message frequency
- [ ] Monitor network traffic
- [ ] Test on different browsers (Chrome, Firefox, Safari)
- [ ] Check for memory leaks during extended play

### Step 7.3: Bug Fixes
- [ ] Fix any collision detection issues
- [ ] Fix any synchronization issues between clients
- [ ] Fix any visual glitches
- [ ] Fix any control responsiveness issues

---

## Phase 8: Documentation and Deployment

### Step 8.1: Create README
- [ ] Document project structure
- [ ] Add setup instructions for backend
- [ ] Add setup instructions for frontend
- [ ] Add how to run the game
- [ ] Add controls documentation
- [ ] Add troubleshooting section

### Step 8.2: Final Verification
- [ ] Clean up code and remove console.logs
- [ ] Ensure all dependencies are in requirements.txt and package.json
- [ ] Test fresh installation on clean environment
- [ ] Verify both backend and frontend start correctly

### Step 8.3: Run the Game
- [ ] Start backend: `cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000`
- [ ] Start frontend: `cd frontend && npm run dev`
- [ ] Open Player 1: `http://localhost:3000?player=1`
- [ ] Open Player 2: `http://localhost:3000?player=2`
- [ ] Play and enjoy!

---

## Quick Reference: File Checklist

### Backend Files
- [ ] `backend/requirements.txt`
- [ ] `backend/game.py`
- [ ] `backend/main.py`

### Frontend Files
- [ ] `frontend/package.json`
- [ ] `frontend/tailwind.config.ts`
- [ ] `frontend/app/globals.css`
- [ ] `frontend/app/layout.tsx`
- [ ] `frontend/app/page.tsx`
- [ ] `frontend/app/components/GameCanvas.tsx`
- [ ] `frontend/app/components/GameControls.tsx`
- [ ] `frontend/app/hooks/useWebSocket.ts`

### Documentation Files
- [ ] `README.md`
- [ ] `implementation.md` (this file)
- [ ] `problemstatement.md`

---

## Estimated Time per Phase

- Phase 1: 30 minutes
- Phase 2: 2-3 hours
- Phase 3: 2-3 hours
- Phase 4: 1 hour
- Phase 5: 1-2 hours
- Phase 6: 1-2 hours
- Phase 7: 1 hour
- Phase 8: 30 minutes

**Total Estimated Time: 9-13 hours**

---

## Notes

- Focus on getting core functionality working first
- Don't worry about perfect styling initially
- Test frequently with two browser tabs
- Server is authoritative - all game logic runs on backend
- Frontend only renders and sends input commands
- Use browser dev tools to debug WebSocket messages
- Keep the retro aesthetic simple and clean

