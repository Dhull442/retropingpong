@echo off
REM Retro Pong Game - Complete Start Script for Windows

echo 🏓 Starting Retro Pong Game - Complete Setup
echo ==========================================

REM Check prerequisites
echo 🔍 Checking prerequisites...

python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is required but not installed.
    pause
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js is required but not installed.
    pause
    exit /b 1
)

npm --version >nul 2>&1
if errorlevel 1 (
    echo ❌ npm is required but not installed.
    pause
    exit /b 1
)

echo ✅ All prerequisites found!

REM Start backend
echo.
echo 🚀 Starting Backend Server...
start "Backend Server" cmd /k "cd backend && start.bat"

REM Wait a moment for backend to start
timeout /t 3 /nobreak >nul

REM Start frontend
echo.
echo 🚀 Starting Frontend Server...
start "Frontend Server" cmd /k "cd frontend && start.bat"

echo.
echo 🎮 Game is starting up!
echo 📡 Backend: http://localhost:8000
echo 🎮 Frontend: http://localhost:3000
echo 🎮 Player 1: http://localhost:3000?player=1
echo 🎮 Player 2: http://localhost:3000?player=2
echo.
echo Both servers are running in separate windows.
echo Close those windows to stop the servers.
echo.
pause
