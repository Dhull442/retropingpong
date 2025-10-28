from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
import asyncio
from game import GameEngine

# Initialize FastAPI app
app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create global GameEngine instance
game_engine = GameEngine()

@app.websocket("/ws/{player_id}")
async def websocket_endpoint(websocket: WebSocket, player_id: int):
    """WebSocket endpoint for game connections"""
    await websocket.accept()
    
    # For single-tab mode, accept player_id 0 as the main client
    if player_id == 0:
        # Register as the main game client
        game_engine.connect_main_client(websocket)
    else:
        # Validate player_id (must be 1 or 2) for backward compatibility
        if player_id not in [1, 2]:
            await websocket.close(code=1008, reason="Invalid player ID")
            return
        
        # Check if player slot is available
        if player_id in game_engine.connected_clients:
            await websocket.close(code=1008, reason="Player slot already taken")
            return
        
        # Register player with GameEngine
        game_engine.connect_player(player_id, websocket)
    
    # Start game loop if not already running
    game_engine.start_game_loop()
    
    # If main client connected and no target score, request target score
    if (player_id == 0 and 
        game_engine.game_state.target_score == 0 and 
        game_engine.game_state.status == "waiting"):
        await game_engine.send_to_main_client({"type": "request_target_score"})
    # If both players connected and no target score, request from player 1
    elif (len(game_engine.connected_clients) == 2 and 
          game_engine.game_state.target_score == 0 and 
          game_engine.game_state.status == "waiting"):
        await game_engine.send_to_player(1, {"type": "request_target_score"})
    
    try:
        # Listen for incoming messages
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Route messages to appropriate handlers
            message_type = message.get("type")
            print(f"Received message from player {player_id}: {message}")
            
            if message_type == "paddle_move":
                direction = message.get("direction")
                game_engine.handle_paddle_move(player_id, direction)
            
            elif message_type == "set_target_score":
                score = message.get("score")
                game_engine.handle_set_target_score(score)
            
            elif message_type == "new_game":
                await game_engine.handle_new_game()
            
            elif message_type == "pause_toggle":
                game_engine.handle_pause_toggle()
    
    except WebSocketDisconnect:
        # Handle disconnection gracefully
        if player_id == 0:
            print("Main client disconnected")
            game_engine.disconnect_main_client()
        else:
            print(f"Player {player_id} disconnected")
            game_engine.disconnect_player(player_id)
    except Exception as e:
        print(f"WebSocket error for player {player_id}: {e}")
        try:
            game_engine.disconnect_player(player_id)
        except:
            pass  # Ignore errors during cleanup

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Pong Game Backend", "status": "running"}

@app.get("/status")
async def get_status():
    """Get current game status"""
    return {
        "connected_players": list(game_engine.connected_clients.keys()),
        "game_state": game_engine.game_state.to_dict()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
