@echo off
chcp 65001 >nul
title North Thailand News Monitor - Starting...

echo ==========================================
echo   North Thailand News Monitor
echo   8 จังหวัดภาคเหนือตอนบน
echo ==========================================
echo.

:: Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:: Check Python installation
echo [*] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [X] Python not found!
    echo Please install Python 3.9 or higher from https://python.org
    pause
    exit /b 1
)

for /f "tokens=*" %%a in ('python --version 2^>^&1') do set PYTHON_VERSION=%%a
echo [OK] Found %PYTHON_VERSION%
echo.

:: Navigate to backend
cd /d "%SCRIPT_DIR%backend"

:: Install dependencies
echo [*] Checking dependencies...
if not exist "installed.flag" (
    echo [*] Installing dependencies for the first time...
    echo This may take a few minutes...
    echo.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [X] Failed to install dependencies
        pause
        exit /b 1
    )
    echo. > installed.flag
    echo [OK] Dependencies installed successfully
) else (
    echo [OK] Dependencies already installed
)
echo.

:: Start the server
echo [*] Starting server...
echo.
echo ==========================================
echo   Server is starting...
echo.
echo   Dashboard: http://localhost:8000/static/index.html
echo   API Docs:  http://localhost:8000/docs
echo   API:       http://localhost:8000/api/v1
echo.
echo   Press Ctrl+C to stop the server
echo ==========================================
echo.

:: Open browser automatically (optional)
:: start http://localhost:8000/static/index.html

:: Run the server
python run.py

:: Keep window open if server crashes
echo.
echo Server stopped.
pause
