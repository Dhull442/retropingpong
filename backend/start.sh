#!/bin/bash

# Retro Pong Backend Start Script
echo "🏓 Starting Retro Pong Backend Server..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Creating one..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if requirements are installed
if [ ! -f "venv/pyvenv.cfg" ] || ! python -c "import fastapi" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

# Start the server
echo "🚀 Starting FastAPI server on http://localhost:8000"
echo "📡 WebSocket endpoint: ws://localhost:8000/ws/{player_id}"
echo "🔗 Health check: http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "----------------------------------------"

uvicorn main:app --reload --host 0.0.0.0 --port 8000
