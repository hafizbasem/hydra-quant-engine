# Hydra Dashboard Starter PowerShell Script
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "   HYDRA TRADING BOT DASHBOARD" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

$python = "python"

# Check if Python exists
if (-not (Test-Path $python)) {
    Write-Host "ERROR: Python not found at $python" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit
}

Write-Host "Using Python: $python" -ForegroundColor Green
Write-Host ""

# Install Flask if needed
Write-Host "Installing Flask..." -ForegroundColor Yellow
& $python -m pip install flask flask-cors --quiet

# Change to script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $scriptDir

Write-Host ""
Write-Host "Starting Dashboard Server..." -ForegroundColor Green
Write-Host "Dashboard will be available at:" -ForegroundColor Yellow
Write-Host "http://localhost:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Opening browser in 3 seconds..." -ForegroundColor Yellow

# Wait a bit
Start-Sleep -Seconds 3

# Open browser
Start-Process "http://localhost:5000"

Write-Host ""
Write-Host "Dashboard is starting..." -ForegroundColor Green
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

# Run the dashboard
& $python simple_dashboard.py 