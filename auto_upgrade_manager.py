#!/usr/bin/env python3
"""
Auto Upgrade Manager - Keeps Everything Up-to-Date
Created: July 16, 2025
Version: 2025.7.16

This module ensures your entire crypto trading bot stays evergreen by:
- Automatically updating all Python packages
- Checking for new versions of tools and frameworks
- Backing up before upgrades
- Rolling back if issues occur
- Scheduling regular update checks
"""

import asyncio
import json
import logging
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

try:
    import aiohttp
except ImportError:
    aiohttp = None
    
try:
    import pkg_resources
except ImportError:
    pkg_resources = None
    
try:
    from packaging import version
except ImportError:
    version = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class AutoUpgradeManager:
    """Manages automatic upgrades for the entire project."""
    
    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent
        self.backup_dir = self.project_root / "backups"
        self.upgrade_log = self.project_root / "upgrade_history.json"
        self.requirements_file = self.project_root / "requirements.txt"
        self.venv_path = self.project_root / "venv"
        
        # Ensure backup directory exists
        self.backup_dir.mkdir(exist_ok=True)
        
        # Load upgrade history
        self.upgrade_history = self._load_upgrade_history()
        
    def _load_upgrade_history(self) -> Dict:
        """Load upgrade history from file."""
        if self.upgrade_log.exists():
            with open(self.upgrade_log, 'r') as f:
                return json.load(f)
        return {"upgrades": [], "rollbacks": []}
    
    def _save_upgrade_history(self):
        """Save upgrade history to file."""
        with open(self.upgrade_log, 'w') as f:
            json.dump(self.upgrade_history, f, indent=2, default=str)
    
    async def check_python_updates(self) -> Dict[str, Dict]:
        """Check for Python package updates."""
        logger.info("Checking for Python package updates...")
        
        updates = {}
        
        if pkg_resources is None:
            logger.warning("pkg_resources not available. Install setuptools.")
            return updates
            
        installed_packages = {pkg.key: pkg.version for pkg in pkg_resources.working_set}
        
        # Read requirements file
        if self.requirements_file.exists():
            with open(self.requirements_file, 'r') as f:
                lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#') and '==' in line:
                    package, current_version = line.split('==')
                    package = package.strip()
                    
                    # Check if update available
                    latest_version = await self._get_latest_version(package)
                    if latest_version and version and version.parse(latest_version) > version.parse(current_version):
                        updates[package] = {
                            'current': current_version,
                            'latest': latest_version,
                            'installed': installed_packages.get(package, 'Not installed')
                        }
        
        return updates
    
    async def _get_latest_version(self, package: str) -> Optional[str]:
        """Get latest version of a package from PyPI."""
        if aiohttp is None:
            logger.warning("aiohttp not available. Install with: pip install aiohttp")
            return None
            
        url = f"https://pypi.org/pypi/{package}/json"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data['info']['version']
        except Exception as e:
            logger.warning(f"Failed to check {package}: {e}")
        
        return None
    
    def backup_project(self) -> Path:
        """Create a backup of the entire project."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_dir / f"backup_{timestamp}"
        
        logger.info(f"Creating backup at {backup_path}")
        
        # Files/dirs to backup
        items_to_backup = [
            "requirements.txt",
            "config.py",
            "core",
            "utils",
            "templates",
            "*.py"
        ]
        
        backup_path.mkdir(exist_ok=True)
        
        for item in items_to_backup:
            if '*' in item:
                # Handle wildcards
                for file in self.project_root.glob(item):
                    if file.is_file():
                        shutil.copy2(file, backup_path / file.name)
            else:
                source = self.project_root / item
                if source.exists():
                    if source.is_file():
                        shutil.copy2(source, backup_path / item)
                    else:
                        shutil.copytree(source, backup_path / item)
        
        # Save current package versions
        self._save_current_versions(backup_path / "package_versions.json")
        
        return backup_path
    
    def _save_current_versions(self, output_file: Path):
        """Save current package versions."""
        if pkg_resources is None:
            logger.warning("pkg_resources not available")
            return
            
        versions = {pkg.key: pkg.version for pkg in pkg_resources.working_set}
        with open(output_file, 'w') as f:
            json.dump(versions, f, indent=2)
    
    async def upgrade_packages(self, packages: Optional[List[str]] = None, dry_run: bool = False) -> Dict:
        """Upgrade specified packages or all packages."""
        results = {
            'successful': [],
            'failed': [],
            'skipped': []
        }
        
        # Create backup first
        if not dry_run:
            backup_path = self.backup_project()
            logger.info(f"Backup created at {backup_path}")
        
        # Get list of packages to upgrade
        if packages is None:
            updates = await self.check_python_updates()
            packages = list(updates.keys())
        
        for package in packages:
            try:
                if dry_run:
                    logger.info(f"[DRY RUN] Would upgrade {package}")
                    results['skipped'].append(package)
                else:
                    logger.info(f"Upgrading {package}...")
                    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", package]
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        results['successful'].append(package)
                        logger.info(f"Successfully upgraded {package}")
                    else:
                        results['failed'].append({
                            'package': package,
                            'error': result.stderr
                        })
                        logger.error(f"Failed to upgrade {package}: {result.stderr}")
            
            except Exception as e:
                results['failed'].append({
                    'package': package,
                    'error': str(e)
                })
                logger.error(f"Error upgrading {package}: {e}")
        
        # Update requirements.txt
        if not dry_run and results['successful']:
            self.update_requirements_file()
        
        # Log upgrade
        if not dry_run:
            self.upgrade_history['upgrades'].append({
                'timestamp': datetime.now().isoformat(),
                'backup_path': str(backup_path) if 'backup_path' in locals() else None,
                'results': results
            })
            self._save_upgrade_history()
        
        return results
    
    def update_requirements_file(self):
        """Update requirements.txt with current versions."""
        logger.info("Updating requirements.txt...")
        
        if pkg_resources is None:
            logger.warning("pkg_resources not available")
            return
        
        # Get current installed versions
        installed = {pkg.key: pkg.version for pkg in pkg_resources.working_set}
        
        # Read current requirements
        if self.requirements_file.exists():
            with open(self.requirements_file, 'r') as f:
                lines = f.readlines()
            
            # Update versions
            new_lines = []
            for line in lines:
                if line.strip() and not line.startswith('#') and '==' in line:
                    package = line.split('==')[0].strip()
                    if package in installed:
                        new_lines.append(f"{package}=={installed[package]}\n")
                    else:
                        new_lines.append(line)
                else:
                    new_lines.append(line)
            
            # Write updated requirements
            with open(self.requirements_file, 'w') as f:
                f.writelines(new_lines)
    
    async def check_system_updates(self) -> Dict:
        """Check for system-level updates (Git, Python, Node.js, etc.)."""
        updates = {}
        
        # Check Python version
        current_python = sys.version.split()[0]
        updates['python'] = {
            'current': current_python,
            'check': 'Visit https://www.python.org/downloads/ for latest version'
        }
        
        # Check Git version
        try:
            result = subprocess.run(['git', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                git_version = result.stdout.strip().split()[-1]
                updates['git'] = {
                    'current': git_version,
                    'check': 'Run: git update-git-for-windows (on Windows)'
                }
        except:
            updates['git'] = {'current': 'Not found', 'check': 'Install Git'}
        
        # Check pip version
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                pip_version = result.stdout.split()[1]
                updates['pip'] = {
                    'current': pip_version,
                    'check': 'Run: python -m pip install --upgrade pip'
                }
        except:
            updates['pip'] = {'current': 'Not found', 'check': 'Install pip'}
        
        return updates
    
    def rollback(self, backup_path: Optional[Union[str, Path]] = None):
        """Rollback to a previous backup."""
        if backup_path is None:
            # Use most recent backup
            backups = sorted(self.backup_dir.glob("backup_*"), reverse=True)
            if not backups:
                logger.error("No backups found!")
                return False
            backup_path = backups[0]
        else:
            backup_path = Path(backup_path)
        
        if not backup_path.exists():
            logger.error(f"Backup not found: {backup_path}")
            return False
        
        logger.info(f"Rolling back to {backup_path}")
        
        try:
            # Restore files
            for item in backup_path.iterdir():
                dest = self.project_root / item.name
                
                if dest.exists():
                    if dest.is_file():
                        dest.unlink()
                    else:
                        shutil.rmtree(dest)
                
                if item.is_file():
                    shutil.copy2(item, dest)
                else:
                    shutil.copytree(item, dest)
            
            # Restore package versions if available
            versions_file = backup_path / "package_versions.json"
            if versions_file.exists():
                with open(versions_file, 'r') as f:
                    versions = json.load(f)
                
                for package, version in versions.items():
                    try:
                        subprocess.run([sys.executable, "-m", "pip", "install", 
                                      f"{package}=={version}"], check=True)
                    except:
                        logger.warning(f"Failed to restore {package}=={version}")
            
            # Log rollback
            self.upgrade_history['rollbacks'].append({
                'timestamp': datetime.now().isoformat(),
                'backup_path': str(backup_path)
            })
            self._save_upgrade_history()
            
            logger.info("Rollback completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            return False
    
    async def auto_upgrade_cycle(self):
        """Run a complete auto-upgrade cycle."""
        logger.info("Starting auto-upgrade cycle...")
        
        # Check for updates
        python_updates = await self.check_python_updates()
        system_updates = await self.check_system_updates()
        
        # Log findings
        logger.info(f"Found {len(python_updates)} Python package updates")
        logger.info("System versions:")
        for tool, info in system_updates.items():
            logger.info(f"  {tool}: {info['current']}")
        
        if python_updates:
            logger.info("Available Python package updates:")
            for pkg, info in python_updates.items():
                logger.info(f"  {pkg}: {info['current']} -> {info['latest']}")
            
            # Perform upgrades
            results = await self.upgrade_packages()
            
            logger.info(f"Upgrade complete: {len(results['successful'])} successful, "
                       f"{len(results['failed'])} failed")
            
            return results
        else:
            logger.info("All packages are up to date!")
            return {'successful': [], 'failed': [], 'skipped': []}


async def main():
    """Main function for testing."""
    manager = AutoUpgradeManager()
    
    # Check for updates
    updates = await manager.check_python_updates()
    print(f"\nFound {len(updates)} available updates:")
    for pkg, info in list(updates.items())[:5]:  # Show first 5
        print(f"  {pkg}: {info['current']} -> {info['latest']}")
    
    # Check system updates
    system_updates = await manager.check_system_updates()
    print("\nSystem versions:")
    for tool, info in system_updates.items():
        print(f"  {tool}: {info['current']}")


if __name__ == "__main__":
    asyncio.run(main()) 