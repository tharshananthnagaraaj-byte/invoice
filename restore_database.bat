@echo off
REM MongoDB Restore Script for Invoice BSAI

echo ========================================
echo MongoDB Database Restore Script
echo ========================================
echo.

REM Check if mongorestore is available
where mongorestore >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: mongorestore not found in PATH
    echo Please ensure MongoDB is installed and added to PATH
    echo Download MongoDB from: https://www.mongodb.com/try/download/community
    echo.
    pause
    exit /b 1
)

REM Check if MongoDB is running
echo Checking MongoDB connection...
mongosh --eval "db.version()" >nul 2>nul
if %errorlevel% neq 0 (
    echo WARNING: MongoDB might not be running locally
    echo.
    echo Please start MongoDB:
    echo   - Windows Service: Services app ^> MongoDB Server
    echo   - Command: mongod
    echo.
    echo Or use MongoDB Atlas ^(cloud^) and update connection string in .env
    echo.
    pause
)

REM Restore databases
echo.
echo Starting database restoration...
echo.

cd /d "%~dp0db"

mongorestore --uri "mongodb://localhost:27017/" .

if %errorlevel% equ 0 (
    echo.
    echo ✓ Database restoration completed successfully!
    echo.
    echo Restored databases:
    echo   - orchTest
    echo   - uatconfig
    echo   - bsaiTest5, bsaiTest6, bsaiTest7
    echo   - And others
    echo.
) else (
    echo.
    echo ✗ Database restoration failed!
    echo Please check:
    echo   1. MongoDB is running
    echo   2. Database files are extracted in the db folder
    echo.
)

pause
