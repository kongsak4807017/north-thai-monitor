@echo off
chcp 65001 >nul
title North Thailand News Monitor - Setup

echo ==========================================
echo   North Thailand News Monitor Setup
echo ==========================================
echo.

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

:: Check Python
echo [*] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [X] Python not found! Please install Python 3.9+
    start https://python.org/downloads
    pause
    exit /b 1
)
python --version
echo [OK] Python found
echo.

:: Install dependencies
cd /d "%SCRIPT_DIR%backend"
echo [*] Installing Python packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo [X] Installation failed
    pause
    exit /b 1
)

echo. > installed.flag
echo [OK] Installation complete!
echo.

:: Create Desktop Shortcut
echo [*] Creating Desktop shortcut...
set "DESKTOP=%USERPROFILE%\Desktop"
set "TARGET=%SCRIPT_DIR%run.bat"
set "SHORTCUT=%DESKTOP%\North Thai Monitor.lnk"
set "ICON=%SCRIPT_DIR%frontend\assets\icon.ico"

powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%SHORTCUT%'); $Shortcut.TargetPath = '%TARGET%'; $Shortcut.WorkingDirectory = '%SCRIPT_DIR%'; $Shortcut.IconLocation = '%SYSTEMROOT%\System32\SHELL32.dll,14'; $Shortcut.Description = 'North Thailand News Monitor'; $Shortcut.Save()"

if exist "%SHORTCUT%" (
    echo [OK] Desktop shortcut created: %SHORTCUT%
) else (
    echo [!] Could not create desktop shortcut
)
echo.

:: Initialize database
echo [*] Initializing database...
python -c "from app.database import init_db; init_db(); print('[OK] Database ready')"
echo.

echo ==========================================
echo   Setup Complete!
echo.
echo   Run the server by:
echo   1. Double-click run.bat in this folder
echo   2. Or use the Desktop shortcut
echo.
echo   Dashboard: http://localhost:8000/static/index.html
echo ==========================================
echo.
pause
