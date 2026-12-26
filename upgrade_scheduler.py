#!/usr/bin/env python3
"""
Upgrade Scheduler - Automated Upgrade Management
Created: July 16, 2025
Version: 2025.7.16

This module schedules and manages automatic upgrades for the crypto trading bot.
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UpgradeScheduler:
    """Manages scheduled upgrades for the project."""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent
        self.schedule_file = self.project_root / "upgrade_schedule.json"
        self.log_file = self.project_root / "logs" / "upgrade_scheduler.log"
        
        # Ensure logs directory exists
        self.log_file.parent.mkdir(exist_ok=True)
        
        # Load schedule
        self.schedule = self._load_schedule()
    
    def _load_schedule(self) -> Dict:
        """Load upgrade schedule from file."""
        if self.schedule_file.exists():
            with open(self.schedule_file, 'r') as f:
                return json.load(f)
        
        # Default schedule
        return {
            "daily_check": {
                "enabled": True,
                "time": "03:00",  # 3 AM
                "last_run": None
            },
            "weekly_upgrade": {
                "enabled": True,
                "day": "Sunday",
                "time": "02:00",  # 2 AM
                "last_run": None
            },
            "auto_upgrade": {
                "enabled": True,
                "max_frequency_hours": 24,
                "skip_major_versions": True,
                "backup_before_upgrade": True
            },
            "notifications": {
                "enabled": True,
                "email": None,
                "webhook": None
            }
        }
    
    def _save_schedule(self):
        """Save schedule to file."""
        with open(self.schedule_file, 'w') as f:
            json.dump(self.schedule, f, indent=2, default=str)
    
    def create_windows_task(self):
        """Create Windows Task Scheduler task for auto-upgrades."""
        logger.info("Creating Windows Task Scheduler task...")
        
        # Create batch file for task
        batch_file = self.project_root / "auto_upgrade_task.bat"
        python_exe = sys.executable
        script_path = self.project_root / "run_upgrade.py"
        
        # Create the run_upgrade.py script
        run_upgrade_content = f'''#!/usr/bin/env python3
"""Auto-upgrade runner script."""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from auto_upgrade_manager import AutoUpgradeManager
from upgrade_scheduler import UpgradeScheduler

async def main():
    """Run scheduled upgrade."""
    scheduler = UpgradeScheduler()
    await scheduler.run_scheduled_upgrade()

if __name__ == "__main__":
    asyncio.run(main())
'''
        
        with open(script_path, 'w') as f:
            f.write(run_upgrade_content)
        
        # Create batch file
        batch_content = f'''@echo off
cd /d "{self.project_root}"
"{python_exe}" "{script_path}"
'''
        
        with open(batch_file, 'w') as f:
            f.write(batch_content)
        
        # Create scheduled task using schtasks
        task_name = "HydraTradingBotAutoUpgrade"
        
        # Delete existing task if exists
        subprocess.run(['schtasks', '/delete', '/tn', task_name, '/f'], 
                      capture_output=True)
        
        # Create new task - runs daily at 3 AM
        cmd = [
            'schtasks', '/create',
            '/tn', task_name,
            '/tr', f'"{batch_file}"',
            '/sc', 'daily',
            '/st', '03:00',
            '/f'  # Force create
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info(f"Successfully created Windows task: {task_name}")
            return True
        else:
            logger.error(f"Failed to create task: {result.stderr}")
            return False
    
    async def run_scheduled_upgrade(self):
        """Run a scheduled upgrade check and upgrade if needed."""
        logger.info("Running scheduled upgrade check...")
        
        try:
            # Import the auto upgrade manager
            from auto_upgrade_manager import AutoUpgradeManager
            
            manager = AutoUpgradeManager(self.project_root)
            
            # Check for updates
            updates = await manager.check_python_updates()
            
            if updates and self.schedule['auto_upgrade']['enabled']:
                # Check frequency limit
                last_upgrade = self.schedule.get('last_upgrade')
                if last_upgrade:
                    last_time = datetime.fromisoformat(last_upgrade)
                    hours_since = (datetime.now() - last_time).total_seconds() / 3600
                    min_hours = self.schedule['auto_upgrade']['max_frequency_hours']
                    
                    if hours_since < min_hours:
                        logger.info(f"Skipping upgrade - only {hours_since:.1f} hours since last upgrade")
                        return
                
                # Filter updates based on settings
                if self.schedule['auto_upgrade']['skip_major_versions']:
                    # Filter out major version updates
                    filtered_updates = {}
                    for pkg, info in updates.items():
                        current_major = info['current'].split('.')[0]
                        latest_major = info['latest'].split('.')[0]
                        if current_major == latest_major:
                            filtered_updates[pkg] = info
                    updates = filtered_updates
                
                if updates:
                    logger.info(f"Found {len(updates)} packages to upgrade")
                    
                    # Perform upgrade
                    results = await manager.upgrade_packages(list(updates.keys()))
                    
                    # Update schedule
                    self.schedule['last_upgrade'] = datetime.now().isoformat()
                    self._save_schedule()
                    
                    # Send notification
                    await self._send_notification(
                        f"Upgrade complete: {len(results['successful'])} successful, "
                        f"{len(results['failed'])} failed"
                    )
                else:
                    logger.info("All packages are up to date")
            else:
                logger.info("No updates available or auto-upgrade disabled")
                
        except Exception as e:
            logger.error(f"Error during scheduled upgrade: {e}")
            await self._send_notification(f"Upgrade error: {str(e)}")
    
    async def _send_notification(self, message: str):
        """Send notification about upgrade status."""
        if not self.schedule['notifications']['enabled']:
            return
        
        logger.info(f"Notification: {message}")
        
        # Webhook notification
        if self.schedule['notifications']['webhook']:
            try:
                import aiohttp
                async with aiohttp.ClientSession() as session:
                    payload = {
                        'text': f"Hydra Trading Bot Upgrade: {message}",
                        'timestamp': datetime.now().isoformat()
                    }
                    await session.post(
                        self.schedule['notifications']['webhook'],
                        json=payload
                    )
            except Exception as e:
                logger.error(f"Failed to send webhook: {e}")
    
    def check_upgrade_needed(self) -> bool:
        """Check if an upgrade should be run based on schedule."""
        now = datetime.now()
        
        # Check daily schedule
        if self.schedule['daily_check']['enabled']:
            check_time = datetime.strptime(
                self.schedule['daily_check']['time'], 
                '%H:%M'
            ).time()
            
            last_run = self.schedule['daily_check'].get('last_run')
            if last_run:
                last_run_date = datetime.fromisoformat(last_run).date()
                if last_run_date < now.date() and now.time() >= check_time:
                    return True
            elif now.time() >= check_time:
                return True
        
        # Check weekly schedule
        if self.schedule['weekly_upgrade']['enabled']:
            target_day = self.schedule['weekly_upgrade']['day']
            check_time = datetime.strptime(
                self.schedule['weekly_upgrade']['time'], 
                '%H:%M'
            ).time()
            
            if now.strftime('%A') == target_day and now.time() >= check_time:
                last_run = self.schedule['weekly_upgrade'].get('last_run')
                if last_run:
                    last_run_date = datetime.fromisoformat(last_run).date()
                    if (now.date() - last_run_date).days >= 7:
                        return True
                else:
                    return True
        
        return False
    
    def get_next_upgrade_time(self) -> Optional[datetime]:
        """Get the next scheduled upgrade time."""
        now = datetime.now()
        next_times = []
        
        # Calculate next daily check
        if self.schedule['daily_check']['enabled']:
            check_time = datetime.strptime(
                self.schedule['daily_check']['time'], 
                '%H:%M'
            ).time()
            
            next_daily = now.replace(
                hour=check_time.hour,
                minute=check_time.minute,
                second=0,
                microsecond=0
            )
            
            if next_daily <= now:
                next_daily += timedelta(days=1)
            
            next_times.append(next_daily)
        
        # Calculate next weekly upgrade
        if self.schedule['weekly_upgrade']['enabled']:
            target_day = self.schedule['weekly_upgrade']['day']
            check_time = datetime.strptime(
                self.schedule['weekly_upgrade']['time'], 
                '%H:%M'
            ).time()
            
            # Find next occurrence of target day
            days_ahead = 0
            for i in range(7):
                test_date = now + timedelta(days=i)
                if test_date.strftime('%A') == target_day:
                    days_ahead = i
                    break
            
            next_weekly = now + timedelta(days=days_ahead)
            next_weekly = next_weekly.replace(
                hour=check_time.hour,
                minute=check_time.minute,
                second=0,
                microsecond=0
            )
            
            if next_weekly <= now:
                next_weekly += timedelta(days=7)
            
            next_times.append(next_weekly)
        
        return min(next_times) if next_times else None


async def main():
    """Main function for testing."""
    scheduler = UpgradeScheduler()
    
    # Show current schedule
    print("Current upgrade schedule:")
    print(json.dumps(scheduler.schedule, indent=2))
    
    # Show next upgrade time
    next_time = scheduler.get_next_upgrade_time()
    if next_time:
        print(f"\nNext scheduled upgrade: {next_time}")
        print(f"Time until next upgrade: {next_time - datetime.now()}")
    
    # Create Windows task
    print("\nCreating Windows scheduled task...")
    if scheduler.create_windows_task():
        print("Task created successfully!")
    else:
        print("Failed to create task (may need admin privileges)")


if __name__ == "__main__":
    asyncio.run(main()) 