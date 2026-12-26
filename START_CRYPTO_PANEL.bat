@echo off
echo ============================================
echo    CRYPTO TRADING SYSTEM + DASHBOARD
echo    50+ Coins | AI Analysis | Grid Bots
echo    Created: July 16, 2025
echo ============================================
echo.

REM Find Python
set PYTHON_CMD=
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    set PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe
    goto :found_python
)

for %%p in (python py) do (
    %%p --version >nul 2>&1
    if not errorlevel 1 (
        set PYTHON_CMD=%%p
        goto :found_python
    )
)

echo ERROR: Python not found!
pause
exit /b 1

:found_python
echo Found Python: %PYTHON_CMD%
echo.

echo [1/2] Installing FastAPI dependencies...
%PYTHON_CMD% -m pip install fastapi uvicorn python-multipart >nul 2>&1

echo.
echo [2/2] Starting Crypto Trading System...
echo.
echo ============================================
echo    API Endpoints:
echo    http://localhost:8000 (Main)
echo    http://localhost:8000/docs (API Docs)
echo ============================================
echo.
echo Features:
echo - Analyzes 50+ cryptocurrencies
echo - AI-powered trading with Grok 4
echo - Automatic grid bot management
echo - 0.4%% profit / 0.7%% loss thresholds
echo - Real-time WebSocket updates
echo.

%PYTHON_CMD% main_crypto_trading.py

pause 