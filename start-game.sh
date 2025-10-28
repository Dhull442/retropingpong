#!/bin/bash

# Retro Pong Game - Complete Start Script
echo "🏓 Starting Retro Pong Game - Complete Setup"
echo "=========================================="

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

if ! command_exists node; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

if ! command_exists npm; then
    echo "❌ npm is required but not installed."
    exit 1
fi

echo "✅ All prerequisites found!"

# Start backend in background
echo ""
echo "🚀 Starting Backend Server..."
cd backend
./start.sh &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 3

# Start frontend
echo ""
echo "🚀 Starting Frontend Server..."
cd frontend
./start.sh &
FRONTEND_PID=$!
cd ..

echo ""
echo "🎮 Game is starting up!"
echo "📡 Backend: http://localhost:8000"
echo "🎮 Frontend: http://localhost:3000"
echo "🎮 Player 1: http://localhost:3000?player=1"
echo "🎮 Player 2: http://localhost:3000?player=2"
echo ""
echo "Press Ctrl+C to stop both servers"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo "✅ Servers stopped. Goodbye!"
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for processes
wait
