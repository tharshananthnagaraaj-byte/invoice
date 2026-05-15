@echo off
REM Local Frontend Startup Script for Invoice BSAI

echo ========================================
echo Starting Invoice BSAI Frontend (React)
echo ========================================

cd /d "%~dp0app\frontend"

REM Check if node_modules exists
if not exist "node_modules" (
    echo Installing dependencies...
    call npm install
)

REM Check if .env.local exists
if not exist ".env.local" (
    echo Creating .env.local from .env.example...
    copy .env.example .env.local
    echo Please update .env.local with your backend URL
)

REM Start frontend server
echo.
echo Starting React development server on http://localhost:3000
echo.
echo Press Ctrl+C to stop the server
echo.

call npm start

pause


