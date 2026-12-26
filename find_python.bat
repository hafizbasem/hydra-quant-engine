@echo off
echo ==========================================
echo    FINDING PYTHON INSTALLATION
echo ==========================================
echo.

echo Checking common Python locations...
echo.

REM Check if python is in PATH
python --version 2>nul
if %errorlevel% == 0 (
    echo Found Python in PATH:
    python --version
    where python
    echo.
    echo Running bot with: python main.py
    python main.py
    pause
    exit /b 0
)

REM Check py launcher
py --version 2>nul
if %errorlevel% == 0 (
    echo Found Python via py launcher:
    py --version
    where py
    echo.
    echo Running bot with: py main.py
    py main.py
    pause
    exit /b 0
)

REM Check common installation paths
set PYTHON_PATHS=C:\Python312 C:\Python311 C:\Python310 C:\Python39 C:\Python38 C:\Python37

for %%p in (%PYTHON_PATHS%) do (
    if exist "%%p\python.exe" (
        echo Found Python at: %%p
        "%%p\python.exe" --version
        echo.
        echo Running bot with: "%%p\python.exe" main.py
        "%%p\python.exe" main.py
        pause
        exit /b 0
    )
)

REM Check user local installation
set USER_PYTHON=%LOCALAPPDATA%\Programs\Python
if exist "%USER_PYTHON%" (
    echo Checking user Python installations...
    for /d %%d in ("%USER_PYTHON%\Python*") do (
        if exist "%%d\python.exe" (
            echo Found Python at: %%d
            "%%d\python.exe" --version
            echo.
            echo Running bot with: "%%d\python.exe" main.py
            "%%d\python.exe" main.py
            pause
            exit /b 0
        )
    )
)

REM Check Windows Store Python
set STORE_PYTHON=%LOCALAPPDATA%\Microsoft\WindowsApps
if exist "%STORE_PYTHON%\python.exe" (
    echo Found Windows Store Python
    "%STORE_PYTHON%\python.exe" --version
    echo.
    echo Running bot with: "%STORE_PYTHON%\python.exe" main.py
    "%STORE_PYTHON%\python.exe" main.py
    pause
    exit /b 0
)

echo.
echo ==========================================
echo    PYTHON NOT FOUND!
echo ==========================================
echo.
echo Python was not found in any common location.
echo.
echo Please ensure Python is installed and try one of these:
echo.
echo 1. Restart your computer to refresh PATH
echo 2. Manually add Python to PATH:
echo    - Right-click "This PC" -> Properties
echo    - Advanced system settings
echo    - Environment Variables
echo    - Add Python installation folder to PATH
echo.
echo 3. Reinstall Python and CHECK "Add Python to PATH"
echo.
pause 