# Auto-Upgrade System Guide
**Created: July 16, 2025**

## Overview

The Hydra Trading Bot now includes a comprehensive auto-upgrade system that keeps your entire project evergreen. This system automatically:

- ✅ Updates all Python packages to their latest versions
- ✅ Checks for security vulnerabilities
- ✅ Detects and resolves dependency conflicts
- ✅ Creates backups before upgrades
- ✅ Provides rollback capabilities
- ✅ Runs on a schedule (daily at 3 AM)

## Components

### 1. **Auto Upgrade Manager** (`auto_upgrade_manager.py`)
- Checks for package updates from PyPI
- Creates full project backups
- Performs safe upgrades with rollback capability
- Updates requirements.txt automatically

### 2. **Dependency Scanner** (`dependency_scanner.py`)
- Scans for dependency conflicts
- Identifies unused packages
- Runs security vulnerability checks
- Suggests optimizations

### 3. **Upgrade Scheduler** (`upgrade_scheduler.py`)
- Manages automated upgrade schedules
- Integrates with Windows Task Scheduler
- Sends notifications (optional)
- Respects frequency limits

## Setup

Run the setup script to enable auto-upgrades:

```batch
SETUP_AUTO_UPGRADE.bat
```

This will:
1. Install required packages
2. Create necessary directories
3. Set up Windows Task Scheduler
4. Create manual upgrade scripts

## Usage

### Manual Upgrade Check
```batch
RUN_MANUAL_UPGRADE.bat
```

### Check for Updates Only (Dry Run)
```python
from auto_upgrade_manager import AutoUpgradeManager
import asyncio

manager = AutoUpgradeManager()
updates = asyncio.run(manager.check_python_updates())
print(f"Found {len(updates)} available updates")
```

### Rollback to Previous Version
```python
from auto_upgrade_manager import AutoUpgradeManager

manager = AutoUpgradeManager()
manager.rollback()  # Rolls back to most recent backup
```

### Scan Dependencies
```python
from dependency_scanner import DependencyScanner

scanner = DependencyScanner()
analysis = scanner.scan_dependencies()
print(f"Security issues: {len(analysis['security_issues'])}")
```

## Configuration

Edit `upgrade_schedule.json` to customize:

```json
{
  "daily_check": {
    "enabled": true,
    "time": "03:00"
  },
  "auto_upgrade": {
    "enabled": true,
    "skip_major_versions": true,
    "backup_before_upgrade": true
  }
}
```

## Safety Features

1. **Automatic Backups**: Before every upgrade
2. **Version Pinning**: Updates requirements.txt
3. **Conflict Detection**: Prevents breaking changes
4. **Major Version Protection**: Skip major updates by default
5. **Frequency Limits**: Prevents too frequent upgrades

## Backup Location

All backups are stored in: `backups/backup_YYYYMMDD_HHMMSS/`

## Logs

Upgrade history is saved in: `upgrade_history.json`

## Troubleshooting

### Python/Package Not Found
The system handles missing packages gracefully and will warn you to install them:
- `pip install aiohttp packaging setuptools`

### Task Scheduler Issues
If the Windows task isn't created:
1. Run the setup script as Administrator
2. Or create the task manually in Task Scheduler

### Rollback After Failed Upgrade
```python
from auto_upgrade_manager import AutoUpgradeManager
AutoUpgradeManager().rollback()
```

## Best Practices

1. **Test After Upgrades**: Always test your bot after automatic upgrades
2. **Review Logs**: Check `upgrade_history.json` regularly
3. **Keep Backups**: Don't delete old backups immediately
4. **Monitor Security**: Review security scan results
5. **Custom Schedule**: Adjust timing based on your trading schedule

## Advanced Features

### Custom Upgrade Filters
```python
# Only upgrade specific packages
manager.upgrade_packages(['pandas', 'numpy', 'ccxt'])
```

### Compatibility Checks
```python
scanner.check_compatibility('pandas', '2.2.3')
```

### Dependency Optimization
```python
optimizations = scanner.optimize_dependencies()
# Remove unused packages
# Consolidate duplicate functionality
```

## Support

For issues or questions:
1. Check `logs/upgrade_scheduler.log`
2. Review `upgrade_history.json`
3. Run dependency scanner for conflicts
4. Use rollback if needed

The auto-upgrade system ensures your Hydra Trading Bot stays current with the latest features, security patches, and performance improvements! 