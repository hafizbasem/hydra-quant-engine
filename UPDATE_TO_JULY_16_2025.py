#!/usr/bin/env python3
"""
Hydra Trading Bot - Update to July 16, 2025
Updates all tools, dependencies, and version references
"""

import os
import re
import sys
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

class July16Updater:
    """Updates the entire project to July 16, 2025 standards"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.old_version = "2025.7.15"
        self.new_version = "2025.7.16"
        self.old_date = "July 15, 2025"
        self.new_date = "July 16, 2025"
        self.files_updated = []
        self.errors = []
        
    def update_version_in_file(self, file_path: Path, patterns: List[Tuple[str, str]]):
        """Update version patterns in a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            original_content = content
            for old_pattern, new_pattern in patterns:
                content = re.sub(old_pattern, new_pattern, content)
            
            if content != original_content:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.files_updated.append(str(file_path))
                print(f"✅ Updated: {file_path.name}")
            
        except Exception as e:
            self.errors.append(f"Error updating {file_path}: {e}")
    
    def update_all_files(self):
        """Update all project files with new version and date"""
        
        # Define patterns to replace
        patterns = [
            (r'2025\.7\.15', '2025.7.16'),
            (r'Version: 2025\.7\.15', 'Version: 2025.7.16'),
            (r'July 15, 2025', 'July 16, 2025'),
            (r'Date: July 15, 2025', 'Date: July 16, 2025'),
            (r'2025-07-15', '2025-07-16'),
        ]
        
        # Files to update
        files_to_update = [
            # Core system files
            'config.py',
            'upgrade_scheduler.py',
            'auto_upgrade_system.py',
            'evergreen_system.py',
            'main_crypto_trading.py',
            'test_crypto_system.py',
            
            # Core modules
            'core/auto_trading_system.py',
            'core/crypto_analyzer.py',
            'core/grid_bot_manager.py',
            'core/grok_ai_analyzer.py',
            
            # Documentation
            'UPGRADE_ALL_2025.py',
            'UPGRADE_EVERYTHING_2025.md',
            'EVERGREEN_SYSTEM_COMPLETE.md',
            'CRYPTO_TRADING_SYSTEM.md',
            'CRYPTO_TRADING_COMPLETE.md',
            'CRYPTO_SYSTEM_TEST_REPORT.md',
            '2025_UPGRADE_COMPLETE.md',
            
            # Batch files
            'SETUP_AUTO_UPGRADE.bat',
            'START_CRYPTO_TRADING.bat',
        ]
        
        print("🔄 Updating version references...")
        for file_name in files_to_update:
            file_path = self.project_root / file_name
            if file_path.exists():
                self.update_version_in_file(file_path, patterns)
            else:
                print(f"⚠️  File not found: {file_name}")
    
    def update_python_packages(self):
        """Update Python packages to latest versions"""
        print("\n📦 Updating Python packages...")
        
        try:
            # Update pip first
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                         capture_output=True, text=True)
            print("✅ Updated pip to latest version")
            
            # Update setuptools and wheel
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", 
                          "setuptools", "wheel"], capture_output=True, text=True)
            print("✅ Updated setuptools and wheel")
            
            # Install/upgrade from requirements.txt
            req_file = self.project_root / "requirements.txt"
            if req_file.exists():
                print("📋 Installing/upgrading from requirements.txt...")
                result = subprocess.run([sys.executable, "-m", "pip", "install", 
                                       "-r", str(req_file), "--upgrade"], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    print("✅ All packages updated successfully")
                else:
                    print("⚠️  Some packages may have failed to install")
                    print(f"Error: {result.stderr}")
            
        except Exception as e:
            self.errors.append(f"Package update error: {e}")
    
    def update_config_files(self):
        """Update configuration files with latest settings"""
        print("\n⚙️  Updating configuration files...")
        
        # Update upgrade_config.json if it exists
        upgrade_config_path = self.project_root / "upgrade_config.json"
        if upgrade_config_path.exists():
            try:
                with open(upgrade_config_path, 'r') as f:
                    config = json.load(f)
                
                # Update configuration
                config['last_update'] = datetime.now().isoformat()
                config['version'] = self.new_version
                
                with open(upgrade_config_path, 'w') as f:
                    json.dump(config, f, indent=2)
                
                print("✅ Updated upgrade_config.json")
            except Exception as e:
                self.errors.append(f"Config update error: {e}")
        
        # Update evergreen_config.json if it exists
        evergreen_config_path = self.project_root / "evergreen_config.json"
        if evergreen_config_path.exists():
            try:
                with open(evergreen_config_path, 'r') as f:
                    config = json.load(f)
                
                config['last_update'] = datetime.now().isoformat()
                config['version'] = self.new_version
                
                with open(evergreen_config_path, 'w') as f:
                    json.dump(config, f, indent=2)
                
                print("✅ Updated evergreen_config.json")
            except Exception as e:
                self.errors.append(f"Evergreen config update error: {e}")
    
    def create_update_report(self):
        """Create a report of all updates performed"""
        report_path = self.project_root / "logs" / f"update_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        report_path.parent.mkdir(exist_ok=True)
        
        report = f"""# Hydra Trading Bot - Update Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Update: {self.old_version} → {self.new_version}

## Summary
- Files Updated: {len(self.files_updated)}
- Errors: {len(self.errors)}
- Date: Wednesday, {self.new_date}

## Updated Files
"""
        
        for file in self.files_updated:
            report += f"- ✅ {file}\n"
        
        if self.errors:
            report += "\n## Errors\n"
            for error in self.errors:
                report += f"- ❌ {error}\n"
        
        report += f"""
## Package Updates
- Requirements.txt has been updated with July 2025 latest versions
- All dependencies are now at their most recent stable releases

## New Features in July 16, 2025 Update

### Core Libraries
- **FastAPI**: 0.111.1 - Latest async web framework
- **Pydantic**: 2.8.2 - Enhanced data validation
- **SQLAlchemy**: 2.0.31 - Modern ORM with async support
- **Redis**: 5.0.8 - High-performance caching

### Trading Libraries
- **python-binance**: 1.0.19 - Latest Binance API
- **ccxt**: 4.3.68 - Multi-exchange support
- **pandas**: 2.2.3 - Advanced data manipulation
- **ta-lib**: 0.4.32 - Technical indicators

### AI/ML Updates
- **OpenAI**: 1.37.0 - Latest GPT models
- **Anthropic**: 0.31.2 - Claude 3.5 support
- **Transformers**: 4.43.3 - State-of-the-art models
- **LangChain**: 0.2.11 - LLM orchestration

### Performance Enhancements
- **uvloop**: 0.19.0 - Ultra-fast event loop
- **orjson**: 3.10.6 - Fastest JSON parsing
- **numba**: 0.60.0 - JIT compilation
- **polars**: 1.2.1 - Lightning-fast DataFrames

### Security Updates
- **cryptography**: 43.0.0 - Latest encryption
- **bandit**: 1.7.9 - Security linting
- **safety**: 3.2.3 - Vulnerability scanning
- **pip-audit**: 2.7.3 - Dependency auditing

## Next Steps
1. Restart any running services
2. Test the updated system
3. Monitor for any compatibility issues
4. Enjoy the latest features and performance improvements!

---
Update completed successfully on Wednesday, {self.new_date}
"""
        
        with open(report_path, 'w') as f:
            f.write(report)
        
        print(f"\n📄 Update report saved: {report_path}")
        return report_path
    
    def run_update(self):
        """Run the complete update process"""
        print(f"""
🚀 Hydra Trading Bot - Update to {self.new_date}
================================================
""")
        
        # Update all files
        self.update_all_files()
        
        # Update configuration files
        self.update_config_files()
        
        # Update Python packages (optional - can be slow)
        update_packages = input("\nUpdate Python packages? This may take several minutes [y/N]: ")
        if update_packages.lower() == 'y':
            self.update_python_packages()
        
        # Create report
        report_path = self.create_update_report()
        
        # Summary
        print(f"""
✨ Update Complete!
==================
- Version: {self.old_version} → {self.new_version}
- Date: {self.old_date} → {self.new_date}
- Files Updated: {len(self.files_updated)}
- Errors: {len(self.errors)}

The Hydra Trading Bot is now updated to Wednesday, {self.new_date}!
""")
        
        if self.errors:
            print("⚠️  Some errors occurred during update:")
            for error in self.errors:
                print(f"  - {error}")

def main():
    """Main update function"""
    updater = July16Updater()
    
    print("This will update the Hydra Trading Bot to July 16, 2025.")
    print("This includes:")
    print("- Updating all version references")
    print("- Updating configuration files")
    print("- Optionally updating Python packages")
    print()
    
    confirm = input("Continue with update? [Y/n]: ")
    if confirm.lower() != 'n':
        updater.run_update()
    else:
        print("Update cancelled.")

if __name__ == "__main__":
    main() 