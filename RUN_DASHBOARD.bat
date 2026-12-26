@echo off
echo ================================================
echo     HYDRA DASHBOARD LAUNCHER
echo ================================================
echo.

set PYTHON=python

echo Installing Flask if needed...
%PYTHON% -m pip install flask flask-cors

echo.
echo Starting Simple Dashboard...
echo.
echo ================================================
echo Dashboard will be available at:
echo http://localhost:5000
echo.
echo If the browser doesn't open automatically,
echo please open it manually and go to:
echo http://localhost:5000
echo ================================================
echo.

REM Start dashboard
%PYTHON% simple_dashboard.py

REM If it fails, show error
if errorlevel 1 (
    echo.
    echo ================================================
    echo ERROR: Dashboard failed to start!
    echo ================================================
    echo.
    echo Trying alternative dashboard...
    %PYTHON% -m flask run --host=0.0.0.0 --port=5000
)

pause 