@echo off
cls
title AL BLACK ARAKANIAN GUY (ABAG) - REAL API VERSION
color 0B

echo.
echo ================================================================================
echo                   ABAG - REAL COINMARKETCAP API VERSION
echo                    AL BLACK ARAKANIAN GUY - LIVE DATA SYSTEM
echo ================================================================================
echo.
echo [INFO] Starting ABAG with Real CoinMarketCap API integration...
echo [API KEY] 54eae4fb-b861-413e-8c2e-924012ccbf7d
echo [INFO] This version fetches REAL prices from CoinMarketCap Pro API!
echo [INFO] If API fails, it uses updated fallback data based on real prices
echo.

:: Kill any existing Python processes
echo [STEP 1] Stopping any running instances...
taskkill /F /IM python.exe >nul 2>&1

:: Wait a moment
timeout /t 2 /nobreak >nul

:: Start the Real API ABAG system
echo [STEP 2] Starting ABAG Real API System...
start /B "" python abag_real_api.py

:: Wait for the server to start
echo [STEP 3] Waiting for server to initialize...
timeout /t 5 /nobreak >nul

:: Open browser
echo [STEP 4] Opening browser...
start "" "http://localhost:5000"

echo.
echo ================================================================================
echo                           REAL API SYSTEM STARTED!
echo ================================================================================
echo.
echo [SUCCESS] ABAG Real API is now running on: http://localhost:5000
echo [DATA SOURCE] CoinMarketCap Pro API (with fallback data)
echo [FEATURES] Real-time prices, automatic updates, live market data
echo.
echo [WHAT YOU'LL SEE:]
echo   - REAL cryptocurrency prices from CoinMarketCap API
echo   - If API works: Green indicator "البيانات الحقيقية من API"
echo   - If API fails: Yellow indicator "البيانات الاحتياطية" (updated manually)
echo   - Automatic refresh every minute
echo   - Manual refresh button available
echo.
echo [CONTROLS:]
echo   - Press 'R' to refresh browser
echo   - Press 'C' to close this window (server keeps running)
echo   - Press 'S' to stop server and exit
echo.

:menu
set /p choice="Choose an option (R/C/S): "
if /i "%choice%"=="R" (
    echo Opening browser...
    start "" "http://localhost:5000"
    goto menu
)
if /i "%choice%"=="C" (
    echo Server is still running in background...
    echo Access ABAG at: http://localhost:5000
    exit /b
)
if /i "%choice%"=="S" (
    echo Stopping ABAG server...
    taskkill /F /IM python.exe >nul 2>&1
    echo Server stopped. Press any key to exit.
    pause >nul
    exit
)
goto menu 