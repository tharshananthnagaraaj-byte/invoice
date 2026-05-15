@echo off
REM Local Backend Startup Script for Invoice BSAI

echo ========================================
echo Starting Invoice BSAI Backend (FastAPI)
echo ========================================

cd /d "%~dp0app\backend"

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Check if .env file exists
if not exist ".env" (
    echo ERROR: .env file not found!
    echo Please copy .env.example to .env and update with your settings
    pause
    exit /b 1
)

REM Start backend server
echo.
echo Starting Uvicorn server on http://127.0.0.1:8000
echo API Docs available at http://127.0.0.1:8000/docs
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000

pause
