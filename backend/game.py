import asyncio
import random
import math
from typing import Dict, Optional, Any
from fastapi import WebSocket


# Game constants
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 600
PADDLE_WIDTH = 10
PADDLE_HEIGHT = 100
BALL_SIZE = 10
BALL_SPEED = 6
PADDLE_SPEED = 8
FRAME_RATE = 60


class GameState:
    def __init__(self):
        # Ball properties
        self.ball_x = CANVAS_WIDTH // 2
        self.ball_y = CANVAS_HEIGHT // 2
        self.ball_vx = 0
        self.ball_vy = 0
        
        # Paddle positions (x and y coordinates)
        self.player1_x = 20  # Left side of screen
        self.player1_y = CANVAS_HEIGHT // 2 - PADDLE_HEIGHT // 2
        self.player2_x = CANVAS_WIDTH - 30  # Right side of screen
        self.player2_y = CANVAS_HEIGHT // 2 - PADDLE_HEIGHT // 2
        
        # Scores
        self.player1_score = 0
        self.player2_score = 0
        self.target_score = 0
        
        # Game status
        self.status = "waiting"  # "waiting", "playing", "paused", "finished"
        self.winner = None
        self.paused = False
        
        # Player movement states
        self.player1_moving = "stop"  # "up", "down", "left", "right", "stop"
        self.player2_moving = "stop"
    
    def reset_ball(self):
        """Reset ball to center with random direction"""
        self.ball_x = CANVAS_WIDTH // 2
        self.ball_y = CANVAS_HEIGHT // 2
        
        # Random direction with consistent speed
        angle = random.uniform(-math.pi/4, math.pi/4)  # -45 to 45 degrees
        if random.choice([True, False]):
            angle += math.pi  # Reverse direction
        
        self.ball_vx = BALL_SPEED * math.cos(angle)
        self.ball_vy = BALL_SPEED * math.sin(angle)
    
    def reset_game(self):
        """Reset entire game state"""
        self.player1_score = 0
        self.player2_score = 0
        self.target_score = 0
        self.status = "waiting"
        self.winner = None
        self.player1_moving = "stop"
        self.player2_moving = "stop"
        self.reset_ball()
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize state to dictionary for JSON transmission"""
        return {
            "ball_x": self.ball_x,
            "ball_y": self.ball_y,
            "ball_vx": self.ball_vx,
            "ball_vy": self.ball_vy,
            "player1_y": self.player1_y,
            "player2_y": self.player2_y,
            "player1_score": self.player1_score,
            "player2_score": self.player2_score,
            "target_score": self.target_score,
            "status": self.status,
            "winner": self.winner,
            "paused": self.paused,
            "player1_moving": self.player1_moving,
            "player2_moving": self.player2_moving
        }


class GameEngine:
    def __init__(self):
        self.game_state = GameState()
        self.connected_clients: Dict[int, WebSocket] = {}
        self.main_client: Optional[WebSocket] = None
        self.game_loop_task: Optional[asyncio.Task] = None
    
    def connect_player(self, player_id: int, websocket: WebSocket):
        """Add player to connected clients"""
        self.connected_clients[player_id] = websocket
    
    def connect_main_client(self, websocket: WebSocket):
        """Connect main client for single-tab mode"""
        self.main_client = websocket
        print("Main client connected")
    
    def disconnect_player(self, player_id: int):
        """Remove player from connected clients"""
        if player_id in self.connected_clients:
            del self.connected_clients[player_id]
    
    def disconnect_main_client(self):
        """Disconnect main client"""
        self.main_client = None
        print("Main client disconnected")
    
    async def broadcast_state(self):
        """Send current game state to all connected clients"""
        state_dict = self.game_state.to_dict()
        message = {"type": "game_state", "data": state_dict}
        
        # Send to main client if connected
        if self.main_client:
            try:
                await self.main_client.send_json(message)
            except Exception:
                print("Main client disconnected")
                self.disconnect_main_client()
        
        # Send to individual players if connected
        if self.connected_clients:
            disconnected_clients = []
            for player_id, websocket in self.connected_clients.items():
                try:
                    await websocket.send_json(message)
                except Exception:
                    disconnected_clients.append(player_id)
            
            # Remove disconnected clients
            for player_id in disconnected_clients:
                self.disconnect_player(player_id)
    
    def update_game_state(self):
        """Update game state based on physics and collisions"""
        if self.game_state.status != "playing":
            return
        
        # Update paddle positions based on movement commands
        if self.game_state.player1_moving == "up":
            self.game_state.player1_y -= PADDLE_SPEED
        elif self.game_state.player1_moving == "down":
            self.game_state.player1_y += PADDLE_SPEED
        
        if self.game_state.player2_moving == "up":
            self.game_state.player2_y -= PADDLE_SPEED
        elif self.game_state.player2_moving == "down":
            self.game_state.player2_y += PADDLE_SPEED
        
        # Clamp paddles to canvas boundaries
        self.game_state.player1_y = max(0, min(CANVAS_HEIGHT - PADDLE_HEIGHT, self.game_state.player1_y))
        self.game_state.player2_y = max(0, min(CANVAS_HEIGHT - PADDLE_HEIGHT, self.game_state.player2_y))
        
        # Update ball position
        self.game_state.ball_x += self.game_state.ball_vx
        self.game_state.ball_y += self.game_state.ball_vy
        
        # Check top/bottom wall collisions
        if self.game_state.ball_y <= 0 or self.game_state.ball_y >= CANVAS_HEIGHT - BALL_SIZE:
            self.game_state.ball_vy = -self.game_state.ball_vy
            # Clamp ball to boundaries
            self.game_state.ball_y = max(0, min(CANVAS_HEIGHT - BALL_SIZE, self.game_state.ball_y))
        
        # Check paddle collisions
        # Player 1 paddle (left side)
        if (self.game_state.ball_x <= PADDLE_WIDTH and 
            self.game_state.ball_y + BALL_SIZE >= self.game_state.player1_y and 
            self.game_state.ball_y <= self.game_state.player1_y + PADDLE_HEIGHT and
            self.game_state.ball_vx < 0):  # Ball moving left
            
            self.game_state.ball_vx = -self.game_state.ball_vx
            # Adjust angle based on hit position on paddle
            hit_pos = (self.game_state.ball_y - self.game_state.player1_y) / PADDLE_HEIGHT
            self.game_state.ball_vy = (hit_pos - 0.5) * BALL_SPEED * 2
        
        # Player 2 paddle (right side)
        if (self.game_state.ball_x + BALL_SIZE >= CANVAS_WIDTH - PADDLE_WIDTH and 
            self.game_state.ball_y + BALL_SIZE >= self.game_state.player2_y and 
            self.game_state.ball_y <= self.game_state.player2_y + PADDLE_HEIGHT and
            self.game_state.ball_vx > 0):  # Ball moving right
            
            self.game_state.ball_vx = -self.game_state.ball_vx
            # Adjust angle based on hit position on paddle
            hit_pos = (self.game_state.ball_y - self.game_state.player2_y) / PADDLE_HEIGHT
            self.game_state.ball_vy = (hit_pos - 0.5) * BALL_SPEED * 2
        
        # Check scoring conditions
        if self.game_state.ball_x < 0:
            # Player 2 scores
            self.game_state.player2_score += 1
            self.reset_ball()
        elif self.game_state.ball_x > CANVAS_WIDTH:
            # Player 1 scores
            self.game_state.player1_score += 1
            self.reset_ball()
        
        # Check win condition
        if (self.game_state.player1_score >= self.game_state.target_score or 
            self.game_state.player2_score >= self.game_state.target_score):
            self.game_state.status = "finished"
            self.game_state.winner = 1 if self.game_state.player1_score >= self.game_state.target_score else 2
    
    def reset_ball(self):
        """Reset ball to center with random direction"""
        self.game_state.reset_ball()
    
    async def game_loop(self):
        """Main game loop running at 60 FPS"""
        while True:
            if self.game_state.status == "playing":
                self.update_game_state()
                await self.broadcast_state()
            elif self.game_state.status == "paused":
                # Still broadcast state when paused to show pause status
                await self.broadcast_state()
            
            await asyncio.sleep(1 / FRAME_RATE)
    
    def start_game_loop(self):
        """Start the game loop if not already running"""
        if self.game_loop_task is None or self.game_loop_task.done():
            self.game_loop_task = asyncio.create_task(self.game_loop())
    
    # Command handlers
    def handle_paddle_move(self, player_id: int, direction: str):
        """Handle paddle movement command"""
        if player_id == 1:
            self.game_state.player1_moving = direction
        elif player_id == 2:
            self.game_state.player2_moving = direction
    
    def handle_set_target_score(self, score: int):
        """Set target score and start game"""
        self.game_state.target_score = score
        self.game_state.status = "playing"
        self.reset_ball()
    
    async def handle_new_game(self):
        """Reset game and request new target score"""
        print("Handling new game request...")
        self.game_state.reset_game()
        print(f"Game state reset. Connected clients: {list(self.connected_clients.keys())}")
        
        # Broadcast the reset game state to all players
        await self.broadcast_state()
        print("Broadcasted reset game state to all players")
        
        # Request target score from main client or player 1
        if self.main_client:
            print("Sending request_target_score to main client")
            await self.send_to_main_client({"type": "request_target_score"})
        elif 1 in self.connected_clients:
            print("Sending request_target_score to player 1")
            await self.send_to_player(1, {"type": "request_target_score"})
        else:
            print("No client connected, cannot request target score")
    
    def handle_pause_toggle(self):
        """Toggle pause state of the game"""
        if self.game_state.status == "playing":
            self.game_state.status = "paused"
            self.game_state.paused = True
            print("Game paused")
        elif self.game_state.status == "paused":
            self.game_state.status = "playing"
            self.game_state.paused = False
            print("Game unpaused")
    
    async def send_to_player(self, player_id: int, message: dict):
        """Send message to specific player"""
        if player_id in self.connected_clients:
            try:
                await self.connected_clients[player_id].send_json(message)
            except Exception as e:
                print(f"Failed to send message to player {player_id}: {e}")
                self.disconnect_player(player_id)
    
    async def send_to_main_client(self, message: dict):
        """Send message to main client"""
        if self.main_client:
            try:
                await self.main_client.send_json(message)
            except Exception as e:
                print(f"Failed to send message to main client: {e}")
                self.disconnect_main_client()
