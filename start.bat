@echo off
chcp 65001 >nul
title North Thailand News Monitor

echo 🗺️  North Thailand News Monitor
echo =================================
echo.

:: Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.9 or higher.
    pause
    exit /b 1
)

echo ✅ Python found

:: Navigate to backend
cd /d "%~dp0backend"

:: Install dependencies if needed
if not exist "installed.flag" (
    echo 📦 Installing dependencies...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Failed to install dependencies
        pause
        exit /b 1
    )
    echo. > installed.flag
    echo ✅ Dependencies installed
) else (
    echo ✅ Dependencies already installed
)

echo.
echo 🚀 Starting server...
echo 📡 API will be available at: http://localhost:8000
echo 📚 API Docs: http://localhost:8000/docs
echo 🌐 Dashboard: http://localhost:8000/static/index.html
echo.
echo Press Ctrl+C to stop the server
echo.

python run.py

pause
