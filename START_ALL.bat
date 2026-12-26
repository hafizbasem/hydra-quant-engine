@echo off
cls
echo ================================================
echo     HYDRA TRADING BOT - COMPLETE SYSTEM
echo     Bot + Dashboard + Auto-Upgrade
echo ================================================
echo.

REM Set Python path
set PYTHON=python

REM Check if Python exists
if not exist "%PYTHON%" (
    echo ERROR: Python not found at %PYTHON%
    echo Please install Python or update the path in this script
    pause
    exit /b 1
)

echo Using Python: %PYTHON%
echo.

echo Choose what to start:
echo.
echo 1. Main Bot with Web Dashboard (Recommended)
echo 2. Crypto Trading System (50+ coins, AI analysis)
echo 3. CLI Bot Only (No dashboard)
echo 4. Setup Auto-Upgrade System
echo 5. Exit
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto :dashboard
if "%choice%"=="2" goto :crypto
if "%choice%"=="3" goto :cli
if "%choice%"=="4" goto :upgrade
if "%choice%"=="5" exit /b 0

echo Invalid choice!
pause
goto :start

:dashboard
echo.
echo Starting Web Dashboard...
start "Hydra Dashboard" /min cmd /c "cd /d %cd% && %PYTHON% web_dashboard.py"
timeout /t 3 /nobreak >nul
echo Opening browser...
start http://localhost:5000
echo.
echo Starting Main Bot...
%PYTHON% main.py
pause
exit /b 0

:crypto
echo.
echo Starting Crypto Trading System...
echo This will analyze 50+ coins with AI
echo.
%PYTHON% main_crypto_trading.py
pause
exit /b 0

:cli
echo.
echo Starting CLI Bot...
%PYTHON% main.py
pause
exit /b 0

:upgrade
echo.
echo Setting up Auto-Upgrade System...
call SETUP_AUTO_UPGRADE.bat
pause
exit /b 0 