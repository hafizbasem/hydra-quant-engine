@echo off
REM Hydra Crypto Trading Bot - Startup Script
REM Version: 2025.7.15

echo ========================================
echo  HYDRA CRYPTO TRADING BOT - July 2025
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8 or higher from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo Python detected:
python --version
echo.

REM Check if required packages are installed
echo Checking dependencies...
python -c "import fastapi" 2>nul
if errorlevel 1 (
    echo.
    echo Installing required packages...
    echo This may take a few minutes on first run...
    echo.
    python -m pip install --upgrade pip
    python -m pip install fastapi uvicorn aiohttp websockets
    python -m pip install pandas numpy
    python -m pip install python-binance
    echo.
)

REM Check if config is set up
echo.
echo Checking configuration...
python -c "import config; print('Config loaded successfully')" 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Configuration not found or invalid
    echo Please check config.py file
    pause
    exit /b 1
)

REM Remind about API keys
echo.
echo ========================================
echo  IMPORTANT: API KEYS REQUIRED
echo ========================================
echo.
echo Before starting, make sure you have configured:
echo.
echo 1. BINANCE_API_KEY and BINANCE_API_SECRET
echo 2. GROK_API_KEY (for Grok 4 AI)
echo.
echo Edit config.py or create a .env file with your keys
echo.
echo Press any key to start the trading bot...
pause >nul

REM Start the trading bot
echo.
echo Starting Hydra Crypto Trading Bot...
echo.
echo Dashboard will be available at: http://localhost:8080
echo.
echo Press Ctrl+C to stop the bot
echo.
python main_crypto_trading.py

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start the trading bot
    echo Check the error messages above
    pause
) 