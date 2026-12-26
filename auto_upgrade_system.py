#!/usr/bin/env python3
"""
Hydra Trading Bot - Auto Upgrade System
Version: 2025.7.15
Keeps everything updated automatically
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import aiohttp
import packaging.version
import requests
from packaging import version

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/auto_upgrade.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AutoUpgradeSystem:
    """Comprehensive auto-upgrade system for the Hydra Trading Bot"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.config_file = self.project_root / "upgrade_config.json"
        self.last_check_file = self.project_root / "data" / "last_upgrade_check.json"
        self.requirements_file = self.project_root / "requirements.txt"
        
        # Ensure directories exist
        (self.project_root / "data").mkdir(exist_ok=True)
        (self.project_root / "logs").mkdir(exist_ok=True)
        
        self.upgrade_config = self.load_upgrade_config()
        
    def load_upgrade_config(self) -> Dict:
        """Load upgrade configuration"""
        default_config = {
            "auto_check_interval_hours": 24,  # Check every 24 hours
            "auto_update_enabled": True,
            "update_types": {
                "python_packages": True,
                "nodejs_packages": True,
                "api_versions": True,
                "documentation": True,
                "security_patches": True
            },
            "exclude_packages": [],  # Packages to never auto-update
            "critical_packages": [  # Always check these
                "requests", "aiohttp", "websockets", "cryptography",
                "sqlalchemy", "redis", "uvloop", "orjson"
            ],
            "api_endpoints": {
                "pypi": "https://pypi.org/pypi/{package}/json",
                "npm": "https://registry.npmjs.org/{package}",
                "github": "https://api.github.com/repos/{owner}/{repo}/releases/latest"
            },
            "version_format": "YYYY.M.D",
            "backup_before_upgrade": True
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            except Exception as e:
                logger.warning(f"Error loading config: {e}. Using defaults.")
        
        # Save default config
        with open(self.config_file, 'w') as f:
            json.dump(default_config, f, indent=2)
        
        return default_config
    
    def save_upgrade_config(self):
        """Save current upgrade configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(self.upgrade_config, f, indent=2)
    
    def should_check_for_updates(self) -> bool:
        """Check if it's time to look for updates"""
        if not self.last_check_file.exists():
            return True
        
        try:
            with open(self.last_check_file, 'r') as f:
                last_check = json.load(f)
            
            last_time = datetime.fromisoformat(last_check['timestamp'])
            hours_since = (datetime.now() - last_time).total_seconds() / 3600
            
            return hours_since >= self.upgrade_config['auto_check_interval_hours']
        except Exception:
            return True
    
    def record_check_time(self):
        """Record the last check time"""
        check_data = {
            'timestamp': datetime.now().isoformat(),
            'version': '2025.7.15'
        }
        with open(self.last_check_file, 'w') as f:
            json.dump(check_data, f, indent=2)
    
    async def check_pypi_package(self, package_name: str) -> Optional[Tuple[str, str]]:
        """Check PyPI for latest package version"""
        try:
            url = self.upgrade_config['api_endpoints']['pypi'].format(package=package_name)
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        latest_version = data['info']['version']
                        return package_name, latest_version
        except Exception as e:
            logger.warning(f"Failed to check {package_name}: {e}")
        return None
    
    async def check_npm_package(self, package_name: str) -> Optional[Tuple[str, str]]:
        """Check NPM for latest package version"""
        try:
            url = self.upgrade_config['api_endpoints']['npm'].format(package=package_name)
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        latest_version = data['dist-tags']['latest']
                        return package_name, latest_version
        except Exception as e:
            logger.warning(f"Failed to check NPM package {package_name}: {e}")
        return None
    
    def parse_requirements(self) -> Dict[str, str]:
        """Parse requirements.txt to get current package versions"""
        packages = {}
        if not self.requirements_file.exists():
            return packages
        
        with open(self.requirements_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '==' in line:
                        name, ver = line.split('==', 1)
                        packages[name.strip()] = ver.strip()
                    elif '>=' in line:
                        name, ver = line.split('>=', 1)
                        packages[name.strip()] = ver.strip()
        
        return packages
    
    async def get_available_updates(self) -> Dict[str, Dict]:
        """Get all available package updates"""
        current_packages = self.parse_requirements()
        updates = {}
        
        # Check Python packages
        if self.upgrade_config['update_types']['python_packages']:
            logger.info("Checking Python package updates...")
            tasks = []
            for package_name in current_packages.keys():
                if package_name not in self.upgrade_config['exclude_packages']:
                    tasks.append(self.check_pypi_package(package_name))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if result and not isinstance(result, Exception):
                    package_name, latest_version = result
                    current_version = current_packages.get(package_name, '0.0.0')
                    
                    try:
                        if version.parse(latest_version) > version.parse(current_version):
                            updates[package_name] = {
                                'type': 'python',
                                'current': current_version,
                                'latest': latest_version,
                                'critical': package_name in self.upgrade_config['critical_packages']
                            }
                    except Exception as e:
                        logger.warning(f"Version comparison error for {package_name}: {e}")
        
        return updates
    
    def create_backup(self) -> str:
        """Create backup before upgrading"""
        if not self.upgrade_config['backup_before_upgrade']:
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = self.project_root / "backups" / f"backup_{timestamp}"
        backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup critical files
        critical_files = [
            "requirements.txt",
            "config.py",
            "main.py",
            "main_with_dashboard.py",
            "core/",
            "utils/",
            "templates/",
            "upgrade_config.json"
        ]
        
        for item in critical_files:
            source = self.project_root / item
            if source.exists():
                import shutil
                if source.is_file():
                    shutil.copy2(source, backup_dir / item)
                else:
                    shutil.copytree(source, backup_dir / item, dirs_exist_ok=True)
        
        logger.info(f"Backup created: {backup_dir}")
        return str(backup_dir)
    
    def update_requirements_file(self, updates: Dict[str, Dict]):
        """Update requirements.txt with new versions"""
        if not updates:
            return
        
        with open(self.requirements_file, 'r') as f:
            lines = f.readlines()
        
        updated_lines = []
        for line in lines:
            original_line = line.strip()
            if original_line and not original_line.startswith('#'):
                if '==' in original_line:
                    package_name = original_line.split('==')[0].strip()
                    if package_name in updates:
                        new_version = updates[package_name]['latest']
                        updated_lines.append(f"{package_name}=={new_version}\n")
                        logger.info(f"Updated {package_name}: {updates[package_name]['current']} -> {new_version}")
                    else:
                        updated_lines.append(line)
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
        
        # Add header with update timestamp
        header = f"# Updated automatically on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        header += f"# Hydra Trading Bot Requirements - Version 2025.7.15+\n\n"
        
        with open(self.requirements_file, 'w') as f:
            f.write(header)
            f.writelines(updated_lines)
    
    def install_updates(self) -> bool:
        """Install the updated packages"""
        try:
            logger.info("Installing updated packages...")
            result = subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", 
                str(self.requirements_file), "--upgrade"
            ], capture_output=True, text=True, check=True)
            
            logger.info("Package installation completed successfully")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Package installation failed: {e}")
            logger.error(f"Error output: {e.stderr}")
            return False
    
    def update_version_numbers(self):
        """Update version numbers in various files"""
        current_date = datetime.now()
        new_version = f"{current_date.year}.{current_date.month}.{current_date.day}"
        
        version_files = [
            ("config.py", "VERSION = "),
            ("main.py", "__version__ = "),
            ("main_with_dashboard.py", "__version__ = "),
            ("UPGRADE_ALL_2025.py", "VERSION = "),
            ("auto_upgrade_system.py", "Version: ")
        ]
        
        for filename, pattern in version_files:
            file_path = self.project_root / filename
            if file_path.exists():
                try:
                    with open(file_path, 'r') as f:
                        content = f.read()
                    
                    # Update version strings
                    import re
                    if pattern == "Version: ":
                        # For comment-style versions
                        content = re.sub(
                            r'Version: \d{4}\.\d{1,2}\.\d{1,2}',
                            f'Version: {new_version}',
                            content
                        )
                    else:
                        # For Python variable versions
                        content = re.sub(
                            rf'{re.escape(pattern)}"[^"]*"',
                            f'{pattern}"{new_version}"',
                            content
                        )
                    
                    with open(file_path, 'w') as f:
                        f.write(content)
                    
                    logger.info(f"Updated version in {filename}")
                except Exception as e:
                    logger.warning(f"Failed to update version in {filename}: {e}")
    
    def generate_upgrade_report(self, updates: Dict[str, Dict], success: bool) -> str:
        """Generate a detailed upgrade report"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        report = f"""
# Hydra Trading Bot - Auto Upgrade Report
Generated: {timestamp}
Status: {'SUCCESS' if success else 'FAILED'}

## Summary
- Total packages checked: {len(self.parse_requirements())}
- Updates available: {len(updates)}
- Critical updates: {sum(1 for u in updates.values() if u.get('critical', False))}

## Updated Packages
"""
        
        if updates:
            for package, info in updates.items():
                status = "✅" if success else "❌"
                critical = " (CRITICAL)" if info.get('critical', False) else ""
                report += f"- {status} {package}: {info['current']} → {info['latest']}{critical}\n"
        else:
            report += "No updates were needed.\n"
        
        report += f"""
## Configuration
- Auto-check interval: {self.upgrade_config['auto_check_interval_hours']} hours
- Auto-update enabled: {self.upgrade_config['auto_update_enabled']}
- Backup before upgrade: {self.upgrade_config['backup_before_upgrade']}

## Next Check
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} + {self.upgrade_config['auto_check_interval_hours']} hours
"""
        
        # Save report
        report_file = self.project_root / "logs" / f"upgrade_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(report_file, 'w') as f:
            f.write(report)
        
        return report
    
    async def run_auto_upgrade(self, force: bool = False) -> bool:
        """Run the complete auto-upgrade process"""
        if not force and not self.should_check_for_updates():
            logger.info("No update check needed yet")
            return True
        
        logger.info("Starting auto-upgrade process...")
        
        try:
            # Get available updates
            updates = await self.get_available_updates()
            
            if not updates:
                logger.info("No updates available")
                self.record_check_time()
                return True
            
            logger.info(f"Found {len(updates)} available updates")
            
            # Create backup if enabled
            backup_path = ""
            if self.upgrade_config['backup_before_upgrade']:
                backup_path = self.create_backup()
            
            # Apply updates
            success = True
            if self.upgrade_config['auto_update_enabled']:
                # Update requirements file
                self.update_requirements_file(updates)
                
                # Install packages
                if not self.install_updates():
                    success = False
                
                # Update version numbers
                if success:
                    self.update_version_numbers()
            
            # Generate report
            report = self.generate_upgrade_report(updates, success)
            logger.info(f"Upgrade process completed. Status: {'SUCCESS' if success else 'FAILED'}")
            
            # Record check time
            self.record_check_time()
            
            return success
            
        except Exception as e:
            logger.error(f"Auto-upgrade process failed: {e}")
            return False
    
    def configure_schedule(self, interval_hours: int = 24):
        """Configure the auto-upgrade schedule"""
        self.upgrade_config['auto_check_interval_hours'] = interval_hours
        self.save_upgrade_config()
        logger.info(f"Auto-upgrade scheduled every {interval_hours} hours")
    
    def enable_auto_update(self, enabled: bool = True):
        """Enable or disable automatic updates"""
        self.upgrade_config['auto_update_enabled'] = enabled
        self.save_upgrade_config()
        logger.info(f"Auto-update {'enabled' if enabled else 'disabled'}")
    
    def add_critical_package(self, package_name: str):
        """Add a package to critical monitoring list"""
        if package_name not in self.upgrade_config['critical_packages']:
            self.upgrade_config['critical_packages'].append(package_name)
            self.save_upgrade_config()
            logger.info(f"Added {package_name} to critical packages")
    
    def exclude_package(self, package_name: str):
        """Exclude a package from auto-updates"""
        if package_name not in self.upgrade_config['exclude_packages']:
            self.upgrade_config['exclude_packages'].append(package_name)
            self.save_upgrade_config()
            logger.info(f"Excluded {package_name} from auto-updates")

async def main():
    """Main function for standalone execution"""
    upgrade_system = AutoUpgradeSystem()
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "check":
            # Just check for updates, don't install
            updates = await upgrade_system.get_available_updates()
            if updates:
                print(f"Found {len(updates)} available updates:")
                for package, info in updates.items():
                    print(f"  - {package}: {info['current']} → {info['latest']}")
            else:
                print("No updates available")
        
        elif command == "force":
            # Force upgrade regardless of schedule
            success = await upgrade_system.run_auto_upgrade(force=True)
            sys.exit(0 if success else 1)
        
        elif command == "configure":
            # Interactive configuration
            print("Auto-Upgrade System Configuration")
            print(f"Current interval: {upgrade_system.upgrade_config['auto_check_interval_hours']} hours")
            
            try:
                new_interval = int(input("New check interval (hours): "))
                upgrade_system.configure_schedule(new_interval)
                
                enable = input("Enable auto-update? (y/n): ").lower() == 'y'
                upgrade_system.enable_auto_update(enable)
                
                print("Configuration updated!")
            except KeyboardInterrupt:
                print("\nConfiguration cancelled")
        
        else:
            print("Usage: python auto_upgrade_system.py [check|force|configure]")
    else:
        # Normal auto-upgrade run
        success = await upgrade_system.run_auto_upgrade()
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main()) 