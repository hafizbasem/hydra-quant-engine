@echo off
REM Setup Auto-Upgrade System for Hydra Trading Bot
REM Created: July 16, 2025
REM This script sets up the evergreen auto-upgrade system

echo ==========================================
echo HYDRA TRADING BOT - AUTO UPGRADE SETUP
echo ==========================================
echo.
echo This will set up automatic upgrades for your bot
echo to keep all dependencies and tools up-to-date.
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python first: https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Installing required packages for auto-upgrade...
python -m pip install --upgrade pip
python -m pip install aiohttp packaging setuptools pip-audit safety

echo.
echo [2/5] Creating backup directory...
if not exist "backups" mkdir backups

echo.
echo [3/5] Creating logs directory...
if not exist "logs" mkdir logs

echo.
echo [4/5] Setting up Windows Task Scheduler task...
echo This will create a daily task to check for updates at 3 AM
echo.

REM Create the run script
echo Creating run_upgrade.py...
(
echo import asyncio
echo import sys
echo from pathlib import Path
echo.
echo # Add project root to path
echo sys.path.insert^(0, str^(Path^(__file__^).parent^)^)
echo.
echo try:
echo     from auto_upgrade_manager import AutoUpgradeManager
echo     from upgrade_scheduler import UpgradeScheduler
echo except ImportError:
echo     print^("Error: Could not import upgrade modules"^)
echo     sys.exit^(1^)
echo.
echo async def main^(^):
echo     """Run scheduled upgrade."""
echo     scheduler = UpgradeScheduler^(^)
echo     await scheduler.run_scheduled_upgrade^(^)
echo.
echo if __name__ == "__main__":
echo     asyncio.run^(main^(^)^)
) > run_upgrade.py

REM Create task scheduler task
echo Creating Windows scheduled task...
python -c "from upgrade_scheduler import UpgradeScheduler; import asyncio; asyncio.run(UpgradeScheduler().create_windows_task())"

if errorlevel 1 (
    echo.
    echo NOTE: Could not create scheduled task automatically.
    echo You may need to run this script as Administrator.
    echo.
    echo To create the task manually:
    echo 1. Open Task Scheduler
    echo 2. Create a new task named "HydraTradingBotAutoUpgrade"
    echo 3. Set it to run daily at 3:00 AM
    echo 4. Set the action to run: "%cd%\auto_upgrade_task.bat"
)

echo.
echo [5/5] Creating manual upgrade script...
(
echo @echo off
echo echo Running manual upgrade check...
echo cd /d "%cd%"
echo python -c "from auto_upgrade_manager import AutoUpgradeManager; import asyncio; asyncio.run(AutoUpgradeManager().auto_upgrade_cycle())"
echo pause
) > RUN_MANUAL_UPGRADE.bat

echo.
echo ==========================================
echo AUTO-UPGRADE SETUP COMPLETE!
echo ==========================================
echo.
echo The following has been set up:
echo.
echo 1. Daily automatic upgrade checks at 3 AM
echo 2. Backup system before each upgrade
echo 3. Rollback capability if issues occur
echo 4. Security vulnerability scanning
echo 5. Dependency conflict detection
echo.
echo To run a manual upgrade check:
echo   - Run: RUN_MANUAL_UPGRADE.bat
echo.
echo To check upgrade history:
echo   - View: upgrade_history.json
echo.
echo To rollback to a previous version:
echo   - Run: python -c "from auto_upgrade_manager import AutoUpgradeManager; AutoUpgradeManager().rollback()"
echo.
pause 