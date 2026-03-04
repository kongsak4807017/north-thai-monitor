# North Thailand News Monitor - PowerShell Runner
# สคริปต์นี้ใช้สำหรับรันระบบด้วย PowerShell

$Host.UI.RawUI.WindowTitle = "North Thailand News Monitor"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   North Thailand News Monitor" -ForegroundColor Yellow
Write-Host "   8 จังหวัดภาคเหนือตอนบน" -ForegroundColor Yellow
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

# Check Python
Write-Host "[*] Checking Python installation..." -ForegroundColor Gray
try {
    $PythonVersion = python --version 2>&1
    Write-Host "[OK] $PythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[X] Python not found!" -ForegroundColor Red
    Write-Host "Please install Python 3.9+ from https://python.org" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Navigate to backend
Set-Location "$ScriptDir\backend"

# Install dependencies
Write-Host "[*] Checking dependencies..." -ForegroundColor Gray
if (-not (Test-Path "installed.flag")) {
    Write-Host "[*] Installing dependencies (first time)..." -ForegroundColor Yellow
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[X] Installation failed" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    New-Item -ItemType File -Name "installed.flag" | Out-Null
    Write-Host "[OK] Dependencies installed" -ForegroundColor Green
} else {
    Write-Host "[OK] Dependencies already installed" -ForegroundColor Green
}
Write-Host ""

# Start server
Write-Host "[*] Starting server..." -ForegroundColor Gray
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   Server is starting..." -ForegroundColor Green
Write-Host ""
Write-Host "   Dashboard: http://localhost:8000/static/index.html" -ForegroundColor Yellow
Write-Host "   API Docs:  http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "   API:       http://localhost:8000/api/v1" -ForegroundColor Yellow
Write-Host ""
Write-Host "   Press Ctrl+C to stop" -ForegroundColor Red
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Run server
python run.py

# Keep window open
Write-Host ""
Write-Host "Server stopped." -ForegroundColor Red
Read-Host "Press Enter to exit"
