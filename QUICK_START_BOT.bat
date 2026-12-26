@echo off
echo ==========================================
echo    HYDRA TRADING BOT - QUICK START
echo    Created: July 16, 2025
echo ==========================================
echo.

REM Find Python
set PYTHON_CMD=
for %%p in (python py) do (
    %%p --version >nul 2>&1
    if not errorlevel 1 (
        set PYTHON_CMD=%%p
        goto :found_python
    )
)

REM Check specific paths
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe
    goto :found_python
)

echo ERROR: Python not found!
echo Please install Python from https://python.org
pause
exit /b 1

:found_python
echo Found Python: %PYTHON_CMD%
%PYTHON_CMD% --version
echo.

echo [1/4] Installing required packages...
echo This may take a few minutes on first run...
%PYTHON_CMD% -m pip install --upgrade pip >nul 2>&1
%PYTHON_CMD% -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo WARNING: Some packages failed to install.
    echo The bot will try to run anyway...
    echo.
)

echo.
echo [2/4] Fixing BinanceClient issues...
%PYTHON_CMD% fix_binance_client.py

echo.
echo [3/4] Checking configuration...
if not exist ".env" (
    echo Creating .env file template...
    (
        echo # Hydra Trading Bot Configuration
        echo # Created: July 16, 2025
        echo.
        echo # Binance API (get from https://www.binance.com/en/my/settings/api-management)
        echo BINANCE_API_KEY=your_binance_api_key_here
        echo BINANCE_API_SECRET=your_binance_secret_key_here
        echo.
        echo # Optional: Use testnet for testing
        echo BINANCE_TESTNET=true
        echo.
        echo # Grok 4 API (already in config.py)
        echo # XAI_API_KEY=your_grok_api_key_here
    ) > .env
    echo.
    echo IMPORTANT: Edit .env file and add your Binance API keys!
    echo.
)

echo.
echo [4/4] Starting Hydra Trading Bot...
echo.
echo ==========================================
echo    BOT CONTROLS:
echo    - Enter 1-7 to select menu options
echo    - Press Ctrl+C to stop the bot
echo ==========================================
echo.

%PYTHON_CMD% main.py

echo.
echo ==========================================
echo    Bot stopped.
echo ==========================================
pause 