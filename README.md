# Retro Pong Game

A classic Pong game with retro styling and real-time multiplayer support, built with FastAPI backend and Next.js frontend.

## Features

- **Real-time Multiplayer**: Two players can play simultaneously using WebSocket connections
- **Retro Styling**: Classic arcade aesthetic with Press Start 2P font and CRT effects
- **Responsive Controls**: Player 1 uses W/S keys, Player 2 uses arrow keys
- **Game States**: Waiting, Playing, and Finished states with proper transitions
- **Score Management**: Configurable target scores (5, 10, 15 points)
- **Auto-reconnection**: Automatic reconnection on connection loss

## Project Structure

```
/pingpong
├── backend/
│   ├── game.py          # Game logic and state management
│   ├── main.py          # FastAPI application with WebSocket endpoints
│   ├── requirements.txt  # Python dependencies
│   └── venv/           # Virtual environment
├── frontend/
│   ├── app/
│   │   ├── components/
│   │   │   ├── GameCanvas.tsx    # Canvas rendering component
│   │   │   └── GameControls.tsx  # Keyboard input handling
│   │   ├── hooks/
│   │   │   └── useWebSocket.ts   # WebSocket connection hook
│   │   ├── globals.css           # Retro styling and CSS variables
│   │   ├── layout.tsx           # Root layout with retro theme
│   │   └── page.tsx             # Main game page
│   ├── package.json
│   └── node_modules/
├── implementation.md    # Step-by-step implementation guide
├── problemstatement.md # Project requirements
└── README.md          # This file
```

## Setup Instructions

### Prerequisites

- Python 3.8+ with pip
- Node.js 18+ with npm
- Git

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Start the backend server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:3000`

## Quick Start

### Option 1: Use Start Scripts (Recommended)

**For macOS/Linux:**
```bash
# Start both backend and frontend automatically
./start-game.sh
```

**For Windows:**
```batch
# Start both backend and frontend automatically
start-game.bat
```

### Option 2: Manual Setup

**Start Backend:**
```bash
# macOS/Linux
cd backend && ./start.sh

# Windows
cd backend && start.bat
```

**Start Frontend:**
```bash
# macOS/Linux
cd frontend && ./start.sh

# Windows
cd frontend && start.bat
```

## How to Play

1. **Start the Game**:
   - Use the start scripts above, or manually start both servers
   - Open two browser tabs
   - Navigate to `http://localhost:3000?player=1` for Player 1
   - Navigate to `http://localhost:3000?player=2` for Player 2

2. **Set Target Score**:
   - Player 1 will see a modal to set the target score
   - Choose from preset options (5, 10, 15) or enter a custom value
   - Click "Start Game" to begin

3. **Controls**:
   - **Player 1**: Use W and S keys to move paddle up and down
   - **Player 2**: Use ↑ and ↓ arrow keys to move paddle up and down

4. **Gameplay**:
   - The ball bounces between paddles and walls
   - Score points by getting the ball past your opponent's paddle
   - First player to reach the target score wins

5. **New Game**:
   - Click "New Game" button after a match ends
   - Player 1 will be prompted to set a new target score

## Game Mechanics

### Physics
- Ball speed: 6 pixels per frame
- Paddle speed: 8 pixels per frame
- Frame rate: 60 FPS
- Ball angle changes based on where it hits the paddle

### Collision Detection
- Top/bottom wall collisions invert ball velocity
- Paddle collisions reverse horizontal velocity and adjust angle
- Scoring occurs when ball goes out of bounds

### Game States
- **Waiting**: Players connecting, target score selection
- **Playing**: Active gameplay with real-time updates
- **Finished**: Game over, winner announced

## Technical Details

### Backend (FastAPI)
- **Game Engine**: Handles physics, collisions, and game state
- **WebSocket Communication**: Real-time bidirectional messaging
- **CORS Support**: Configured for localhost development
- **Message Types**:
  - `paddle_move`: Player input commands
  - `set_target_score`: Game configuration
  - `new_game`: Reset game state
  - `game_state`: Broadcast current state
  - `request_target_score`: Prompt for score setting

### Frontend (Next.js + TypeScript)
- **React Hooks**: Custom WebSocket hook for connection management
- **Canvas Rendering**: HTML5 Canvas for game graphics
- **Keyboard Input**: Event listeners for player controls
- **State Management**: React state for UI and game data
- **Retro Styling**: CSS with Press Start 2P font and CRT effects

## Development

### Running in Development Mode

1. **Backend** (Terminal 1):
   ```bash
   cd backend
   source venv/bin/activate
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Frontend** (Terminal 2):
   ```bash
   cd frontend
   npm run dev
   ```

3. **Test the Game**:
   - Open `http://localhost:3000?player=1`
   - Open `http://localhost:3000?player=2` in another tab
   - Play the game!

### Building for Production

1. **Backend**: No build step required, just run with uvicorn
2. **Frontend**:
   ```bash
   cd frontend
   npm run build
   npm start
   ```

## Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**:
   - Ensure backend is running on port 8000
   - Check firewall settings
   - Verify CORS configuration

2. **Player Slot Already Taken**:
   - Refresh the browser tab
   - Wait for the other player to disconnect
   - Restart the backend server

3. **Game Not Starting**:
   - Ensure both players are connected
   - Player 1 must set a target score
   - Check browser console for errors

4. **Controls Not Working**:
   - Ensure the browser tab has focus
   - Check that the correct keys are being pressed
   - Verify WebSocket connection is active

### Debug Mode

- **Backend**: Add `print()` statements in `game.py` and `main.py`
- **Frontend**: Use browser developer tools console
- **WebSocket**: Monitor Network tab in browser dev tools

## API Endpoints

### WebSocket Endpoints
- `ws://localhost:8000/ws/{player_id}` - Game connection (player_id: 1 or 2)

### HTTP Endpoints
- `GET /` - Health check
- `GET /status` - Current game status and connected players

## Dependencies

### Backend
- `fastapi==0.104.1` - Web framework
- `uvicorn[standard]==0.24.0` - ASGI server
- `websockets==12.0` - WebSocket support

### Frontend
- `next@16.0.0` - React framework
- `react@19.2.0` - UI library
- `typescript@^5` - Type safety
- `tailwindcss@^4` - Styling

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly with two browser tabs
5. Submit a pull request

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Inspired by the classic Pong game from Atari
- Built with modern web technologies
- Retro styling inspired by arcade games of the 1970s-80s

---

**Enjoy playing Retro Pong!** 🏓
