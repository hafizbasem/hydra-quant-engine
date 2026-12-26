@echo off
echo ==========================================
echo    HYDRA TRADING BOT - STARTUP
echo    Created: July 16, 2025
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python:
    echo 1. Download from: https://www.python.org/downloads/
    echo 2. During installation, CHECK "Add Python to PATH"
    echo 3. After installation, restart this script
    echo.
    pause
    exit /b 1
)

echo Python detected:
python --version
echo.

REM Check current directory
echo Current directory: %cd%
echo.

REM Check if we're in the right directory
if not exist "main.py" (
    echo ERROR: main.py not found in current directory
    echo Please run this script from the project_hydra folder
    pause
    exit /b 1
)

echo Starting Hydra Trading Bot...
echo.
echo IMPORTANT: Make sure you have configured:
echo 1. API Keys in config.py or .env file
echo 2. Binance API credentials
echo 3. Grok 4 API key
echo.
echo Press Ctrl+C to stop the bot
echo.

REM Run the main bot
python main.py

if errorlevel 1 (
    echo.
    echo ==========================================
    echo Bot stopped with errors
    echo ==========================================
    echo.
    echo Common issues:
    echo 1. Missing dependencies - Run: pip install -r requirements.txt
    echo 2. Missing API keys - Check config.py
    echo 3. Network issues - Check internet connection
    echo.
)

pause 