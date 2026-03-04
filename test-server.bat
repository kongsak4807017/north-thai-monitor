@echo off
echo Testing server connection...
echo.

:: Test if server is running
curl -s http://localhost:8000/ >nul 2>&1
if %errorlevel% == 0 (
    echo [OK] Server is running!
    echo.
    echo Try opening:
    echo   http://localhost:8000/static/index.html
    echo.
    curl -s http://localhost:8000/ | findstr "name"
) else (
    echo [X] Server is NOT running!
    echo.
    echo To start the server, run:
    echo   run.bat
    echo.
    pause
)
