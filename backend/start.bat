@echo off
REM Retro Pong Backend Start Script for Windows

echo 🏓 Starting Retro Pong Backend Server...

REM Check if virtual environment exists
if not exist "venv" (
    echo ❌ Virtual environment not found. Creating one...
    python -m venv venv
)

REM Activate virtual environment
echo 🔧 Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo 📦 Installing dependencies...
    pip install -r requirements.txt
)

REM Start the server
echo 🚀 Starting FastAPI server on http://localhost:8000
echo 📡 WebSocket endpoint: ws://localhost:8000/ws/{player_id}
echo 🔗 Health check: http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo ----------------------------------------

uvicorn main:app --reload --host 0.0.0.0 --port 8000
