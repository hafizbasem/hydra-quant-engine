@echo off
echo ============================================
echo    HYDRA TRADING BOT + WEB DASHBOARD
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

echo [1/3] Checking dependencies...
%PYTHON_CMD% -m pip install flask flask-cors pandas numpy >nul 2>&1

echo.
echo [2/3] Starting Web Dashboard Server...
echo.
echo ============================================
echo    Dashboard will open at:
echo    http://localhost:5000
echo ============================================
echo.

REM Start the web dashboard in a new window
start "Hydra Web Dashboard" /min cmd /c "%PYTHON_CMD% web_dashboard.py"

REM Wait a moment for the server to start
timeout /t 3 /nobreak >nul

echo [3/3] Opening Dashboard in Browser...
start http://localhost:5000

echo.
echo ============================================
echo    DASHBOARD STARTED!
echo ============================================
echo.
echo The dashboard is now running at:
echo http://localhost:5000
echo.
echo Features available:
echo - Real-time trading statistics
echo - Active bot monitoring
echo - Performance charts
echo - Trade history
echo - Bot management
echo.
echo To stop: Close this window and the dashboard window
echo.

REM Now start the main bot
echo Starting main trading bot...
echo.
%PYTHON_CMD% main.py

pause 