@echo off
echo Opening Hydra Dashboard...
echo.
echo If the dashboard is not running, please run:
echo RUN_DASHBOARD.bat
echo.
echo Opening browser to http://localhost:5000
timeout /t 2 /nobreak >nul
start http://localhost:5000 