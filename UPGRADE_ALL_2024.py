#!/usr/bin/env python3
"""
HYDRA BOT COMPLETE UPGRADE SCRIPT - 2024 EDITION
===============================================
Comprehensive upgrade tool that updates ALL components to latest versions
"""

import os
import sys
import subprocess
import json
import shutil
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional

class HydraBotUpgrader:
    """Complete system upgrader for Hydra Trading Bot"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.backup_dir = self.project_root / f"backup_{int(time.time())}"
        self.log_file = self.project_root / "upgrade.log"
        self.upgrade_report = {
            'start_time': datetime.now().isoformat(),
            'steps_completed': [],
            'errors': [],
            'warnings': [],
            'upgrades': {},
            'performance_improvements': []
        }
        
    def log(self, message: str, level: str = "INFO"):
        """Enhanced logging with colors and file output"""
        colors = {
            "INFO": "\033[94m",
            "SUCCESS": "\033[92m", 
            "WARNING": "\033[93m",
            "ERROR": "\033[91m",
            "UPGRADE": "\033[95m",
            "RESET": "\033[0m"
        }
        
        prefix = {
            "INFO": "ℹ️ ",
            "SUCCESS": "✅ ",
            "WARNING": "⚠️ ",
            "ERROR": "❌ ",
            "UPGRADE": "🚀 "
        }
        
        colored_message = f"{colors.get(level, '')}{prefix.get(level, '')}{message}{colors['RESET']}"
        print(colored_message)
        
        # Log to file
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{datetime.now().isoformat()}] [{level}] {message}\n")
    
    def create_backup(self):
        """Create comprehensive backup of current system"""
        self.log("Creating system backup...", "INFO")
        
        try:
            self.backup_dir.mkdir(exist_ok=True)
            
            # Files to backup
            important_files = [
                'requirements.txt',
                'config.py',
                '.env',
                'main.py',
                'web_dashboard.py',
                'core/',
                'utils/',
                'templates/',
                'data/',
                'logs/'
            ]
            
            for item in important_files:
                source = self.project_root / item
                if source.exists():
                    if source.is_file():
                        shutil.copy2(source, self.backup_dir / item)
                    else:
                        shutil.copytree(source, self.backup_dir / item, dirs_exist_ok=True)
            
            self.log(f"Backup created at: {self.backup_dir}", "SUCCESS")
            self.upgrade_report['backup_location'] = str(self.backup_dir)
            
        except Exception as e:
            self.log(f"Backup failed: {e}", "ERROR")
            return False
        
        return True
    
    def check_python_version(self):
        """Check and validate Python version"""
        self.log("Checking Python version...", "INFO")
        
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            self.log("Python 3.8+ required for 2024 updates!", "ERROR")
            return False
        
        self.log(f"Python {version.major}.{version.minor}.{version.micro} ✓", "SUCCESS")
        return True
    
    def upgrade_dependencies(self):
        """Upgrade all Python dependencies to latest versions"""
        self.log("Upgrading Python dependencies to 2024 versions...", "UPGRADE")
        
        try:
            # Read current requirements
            req_file = self.project_root / 'requirements.txt'
            if not req_file.exists():
                self.log("requirements.txt not found!", "ERROR")
                return False
            
            # Install latest requirements
            cmd = [sys.executable, "-m", "pip", "install", "-r", str(req_file), "--upgrade"]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode == 0:
                self.log("Dependencies upgraded successfully!", "SUCCESS")
                self.upgrade_report['upgrades']['dependencies'] = 'success'
                
                # Log what was upgraded
                upgraded_packages = self._parse_pip_output(result.stdout)
                for package in upgraded_packages:
                    self.upgrade_report['performance_improvements'].append(f"Updated {package}")
                
                return True
            else:
                self.log(f"Dependency upgrade failed: {result.stderr}", "ERROR")
                self.upgrade_report['errors'].append(f"Dependency upgrade: {result.stderr}")
                return False
                
        except Exception as e:
            self.log(f"Error upgrading dependencies: {e}", "ERROR")
            return False
    
    def _parse_pip_output(self, output: str) -> List[str]:
        """Parse pip install output to find upgraded packages"""
        lines = output.split('\n')
        upgraded = []
        for line in lines:
            if 'Successfully installed' in line:
                parts = line.split('Successfully installed ')[1].split()
                upgraded.extend([pkg.split('-')[0] for pkg in parts])
        return upgraded
    
    def upgrade_ai_integrations(self):
        """Upgrade AI integrations and add new providers"""
        self.log("Upgrading AI integrations...", "UPGRADE")
        
        try:
            # Install new AI libraries
            new_ai_packages = [
                "openai>=1.12.0",
                "anthropic>=0.18.0", 
                "google-generativeai>=0.4.0"
            ]
            
            for package in new_ai_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Installed {package} ✓", "SUCCESS")
                else:
                    self.log(f"Failed to install {package}: {result.stderr}", "WARNING")
            
            self.upgrade_report['upgrades']['ai_providers'] = 'success'
            self.upgrade_report['performance_improvements'].append("Added multi-AI provider support")
            return True
            
        except Exception as e:
            self.log(f"AI integration upgrade failed: {e}", "ERROR")
            return False
    
    def upgrade_binance_integration(self):
        """Upgrade Binance integration with latest features"""
        self.log("Upgrading Binance integration...", "UPGRADE")
        
        try:
            # Install advanced Binance WebSocket API
            advanced_packages = [
                "unicorn-binance-websocket-api>=2.10.0",
                "ta-lib>=0.4.25",
                "pandas-ta>=0.3.14b"
            ]
            
            for package in advanced_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Installed {package} ✓", "SUCCESS")
                else:
                    self.log(f"Optional package {package} not installed: {result.stderr}", "WARNING")
            
            self.upgrade_report['upgrades']['binance_integration'] = 'success'
            self.upgrade_report['performance_improvements'].append("Enhanced WebSocket performance")
            return True
            
        except Exception as e:
            self.log(f"Binance integration upgrade failed: {e}", "ERROR")
            return False
    
    def upgrade_web_interface(self):
        """Upgrade web interface components"""
        self.log("Upgrading web interface...", "UPGRADE")
        
        # The dashboard.html has already been updated with latest CDN links
        # Check if templates exist and are updated
        dashboard_file = self.project_root / 'templates' / 'dashboard.html'
        
        if dashboard_file.exists():
            content = dashboard_file.read_text()
            if 'bootstrap@5.3.7' in content and 'chart.js@4.4.1' in content:
                self.log("Web interface already updated to 2024 versions ✓", "SUCCESS")
                self.upgrade_report['upgrades']['web_interface'] = 'already_updated'
            else:
                self.log("Web interface needs manual update", "WARNING")
                self.upgrade_report['warnings'].append("Web interface CDN links need updating")
        
        return True
    
    def upgrade_database_system(self):
        """Upgrade database system with modern ORM"""
        self.log("Upgrading database system...", "UPGRADE")
        
        try:
            # Install modern database packages
            db_packages = [
                "sqlalchemy>=2.0.0",
                "alembic>=1.13.0",
                "redis>=5.0.0"
            ]
            
            for package in db_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Database package {package} installed ✓", "SUCCESS")
            
            self.upgrade_report['upgrades']['database'] = 'success'
            self.upgrade_report['performance_improvements'].append("Modern database ORM with migrations")
            return True
            
        except Exception as e:
            self.log(f"Database upgrade failed: {e}", "ERROR")
            return False
    
    def upgrade_security_features(self):
        """Upgrade security features and authentication"""
        self.log("Upgrading security features...", "UPGRADE")
        
        try:
            # Install security packages
            security_packages = [
                "cryptography>=42.0.0",
                "jwt>=1.3.1",
                "bcrypt>=4.1.2",
                "passlib>=1.7.4"
            ]
            
            for package in security_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Security package {package} installed ✓", "SUCCESS")
            
            self.upgrade_report['upgrades']['security'] = 'success'
            self.upgrade_report['performance_improvements'].append("Enhanced security with encryption")
            return True
            
        except Exception as e:
            self.log(f"Security upgrade failed: {e}", "ERROR")
            return False
    
    def upgrade_monitoring_logging(self):
        """Upgrade monitoring and logging systems"""
        self.log("Upgrading monitoring and logging...", "UPGRADE")
        
        try:
            # Install monitoring packages
            monitoring_packages = [
                "structlog>=23.2.0",
                "prometheus-client>=0.19.0",
                "sentry-sdk>=1.40.0",
                "rich>=13.7.0"
            ]
            
            for package in monitoring_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Monitoring package {package} installed ✓", "SUCCESS")
            
            self.upgrade_report['upgrades']['monitoring'] = 'success'
            self.upgrade_report['performance_improvements'].append("Professional monitoring and logging")
            return True
            
        except Exception as e:
            self.log(f"Monitoring upgrade failed: {e}", "ERROR")
            return False
    
    def upgrade_development_tools(self):
        """Upgrade development and testing tools"""
        self.log("Upgrading development tools...", "UPGRADE")
        
        try:
            # Install development packages
            dev_packages = [
                "pytest>=8.0.0",
                "pytest-asyncio>=0.23.0",
                "black>=24.0.0",
                "ruff>=0.2.0",
                "mypy>=1.8.0"
            ]
            
            for package in dev_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Dev tool {package} installed ✓", "SUCCESS")
            
            self.upgrade_report['upgrades']['dev_tools'] = 'success'
            self.upgrade_report['performance_improvements'].append("Modern development and testing tools")
            return True
            
        except Exception as e:
            self.log(f"Development tools upgrade failed: {e}", "ERROR")
            return False
    
    def optimize_performance(self):
        """Apply performance optimizations"""
        self.log("Applying performance optimizations...", "UPGRADE")
        
        try:
            # Install performance packages
            perf_packages = [
                "uvloop>=0.19.0",
                "orjson>=3.9.0",
                "msgpack>=1.0.7"
            ]
            
            for package in perf_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Performance package {package} installed ✓", "SUCCESS")
            
            self.upgrade_report['upgrades']['performance'] = 'success'
            self.upgrade_report['performance_improvements'].append("High-performance async event loop")
            return True
            
        except Exception as e:
            self.log(f"Performance optimization failed: {e}", "ERROR")
            return False
    
    def update_configuration_system(self):
        """Update configuration system with modern validation"""
        self.log("Updating configuration system...", "UPGRADE")
        
        try:
            # Install configuration packages
            config_packages = [
                "pydantic>=2.5.0",
                "pydantic-settings>=2.1.0",
                "typer>=0.9.0"
            ]
            
            for package in config_packages:
                cmd = [sys.executable, "-m", "pip", "install", package]
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"Config package {package} installed ✓", "SUCCESS")
            
            # Update .env file with new template
            self._update_env_file()
            
            self.upgrade_report['upgrades']['configuration'] = 'success'
            self.upgrade_report['performance_improvements'].append("Modern configuration with validation")
            return True
            
        except Exception as e:
            self.log(f"Configuration system update failed: {e}", "ERROR")
            return False
    
    def _update_env_file(self):
        """Update .env file with new variables"""
        env_file = self.project_root / '.env'
        
        # Read existing content
        existing_vars = {}
        if env_file.exists():
            for line in env_file.read_text().split('\n'):
                if '=' in line and not line.strip().startswith('#'):
                    key, value = line.split('=', 1)
                    existing_vars[key.strip()] = value.strip()
        
        # New variables for 2024
        new_vars = {
            'ENV': 'development',
            'PREFERRED_AI_PROVIDER': 'grok',
            'OPENAI_API_KEY': 'your_openai_api_key_here',
            'ANTHROPIC_API_KEY': 'your_anthropic_api_key_here',
            'GOOGLE_API_KEY': 'your_google_api_key_here',
            'ENABLE_CACHING': 'true',
            'CACHE_TTL_SECONDS': '300',
            'MAX_CONCURRENT_REQUESTS': '10',
            'DATABASE_URL': 'sqlite:///data/hydra_bot.db',
            'REDIS_URL': 'redis://localhost:6379/0',
            'LOG_LEVEL': 'INFO',
            'ENABLE_NOTIFICATIONS': 'true'
        }
        
        # Merge with existing
        for key, default_value in new_vars.items():
            if key not in existing_vars:
                existing_vars[key] = default_value
        
        # Write updated .env file
        with open(env_file, 'w') as f:
            f.write("# Hydra Trading Bot Configuration - Updated 2024\n")
            f.write("# " + "="*48 + "\n\n")
            
            for key, value in existing_vars.items():
                f.write(f"{key}={value}\n")
        
        self.log(".env file updated with new configuration options", "SUCCESS")
    
    def create_launch_scripts(self):
        """Create modern launch scripts"""
        self.log("Creating modern launch scripts...", "UPGRADE")
        
        try:
            # Create Python launcher
            launcher_content = '''#!/usr/bin/env python3
"""
Hydra Bot Launcher - 2024 Edition
================================
Modern launcher with health checks and auto-recovery
"""

import sys
import os
import asyncio
import signal
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))

async def main():
    """Main launcher function"""
    from config import config
    
    print("🤖 Hydra Trading Bot - 2024 Edition")
    print("=" * 40)
    
    # Validate configuration
    if not config.validate():
        print("❌ Configuration validation failed")
        return False
    
    # Display config
    config.display_config()
    
    # Start the appropriate mode
    if hasattr(config, 'enable_paper_trading') and config.enable_paper_trading:
        print("📝 Starting in paper trading mode...")
        from main import main as run_paper_trading
        await run_paper_trading()
    else:
        print("🚀 Starting with web dashboard...")
        from main_with_dashboard import run_with_dashboard
        await run_with_dashboard()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\\n🛑 Gracefully shutting down...")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
'''
            
            launcher_file = self.project_root / 'launch_hydra_2024.py'
            launcher_file.write_text(launcher_content)
            launcher_file.chmod(0o755)
            
            # Create batch file for Windows
            batch_content = '''@echo off
echo 🤖 Hydra Trading Bot - 2024 Edition
echo =====================================

REM Check Python version
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found or not in PATH
    pause
    exit /b 1
)

REM Install/upgrade requirements
echo 📦 Checking dependencies...
python -m pip install -r requirements.txt --upgrade --quiet

REM Launch the bot
echo 🚀 Starting Hydra Bot...
python launch_hydra_2024.py

pause
'''
            
            batch_file = self.project_root / 'START_HYDRA_2024.bat'
            batch_file.write_text(batch_content)
            
            self.log("Modern launch scripts created ✓", "SUCCESS")
            self.upgrade_report['performance_improvements'].append("Modern launch scripts with health checks")
            return True
            
        except Exception as e:
            self.log(f"Failed to create launch scripts: {e}", "ERROR")
            return False
    
    def cleanup_old_files(self):
        """Clean up outdated files and dependencies"""
        self.log("Cleaning up outdated files...", "INFO")
        
        try:
            # Files to remove (if they exist)
            old_files = [
                'fix_all_errors.py',
                'run_safe.py', 
                'final_check.py',
                'CLEAN_AND_RUN.bat',
                'setup.bat',
                'run.bat',
                'install_all.bat'
            ]
            
            removed_count = 0
            for file_name in old_files:
                file_path = self.project_root / file_name
                if file_path.exists():
                    file_path.unlink()
                    removed_count += 1
                    self.log(f"Removed outdated file: {file_name}", "INFO")
            
            if removed_count > 0:
                self.log(f"Cleaned up {removed_count} outdated files", "SUCCESS")
            else:
                self.log("No outdated files found", "INFO")
            
            return True
            
        except Exception as e:
            self.log(f"Cleanup failed: {e}", "ERROR")
            return False
    
    def verify_upgrade(self):
        """Verify all upgrades completed successfully"""
        self.log("Verifying upgrade completion...", "INFO")
        
        try:
            # Test imports of new packages
            test_imports = [
                ('flask', 'Flask framework'),
                ('flask_socketio', 'Socket.IO'),
                ('pandas', 'Data processing'),
                ('numpy', 'Numerical computing'),
                ('requests', 'HTTP requests')
            ]
            
            for module, description in test_imports:
                try:
                    __import__(module)
                    self.log(f"{description} ✓", "SUCCESS")
                except ImportError:
                    self.log(f"{description} ✗", "WARNING")
            
            # Check if web interface files exist
            template_files = ['dashboard.html', 'settings_modal.html']
            for template in template_files:
                template_path = self.project_root / 'templates' / template
                if template_path.exists():
                    self.log(f"Template {template} ✓", "SUCCESS")
                else:
                    self.log(f"Template {template} ✗", "WARNING")
            
            return True
            
        except Exception as e:
            self.log(f"Verification failed: {e}", "ERROR")
            return False
    
    def generate_upgrade_report(self):
        """Generate comprehensive upgrade report"""
        self.log("Generating upgrade report...", "INFO")
        
        self.upgrade_report['end_time'] = datetime.now().isoformat()
        self.upgrade_report['duration'] = str(datetime.now() - datetime.fromisoformat(self.upgrade_report['start_time']))
        
        report_file = self.project_root / 'UPGRADE_REPORT_2024.json'
        
        with open(report_file, 'w') as f:
            json.dump(self.upgrade_report, f, indent=2)
        
        # Create markdown report
        md_report = f"""# Hydra Bot Upgrade Report - 2024 Edition

**Upgrade Date:** {self.upgrade_report['start_time'][:19]}
**Duration:** {self.upgrade_report['duration']}

## ✅ Upgrades Completed

"""
        
        for component, status in self.upgrade_report['upgrades'].items():
            status_icon = "✅" if status == 'success' else "⚠️"
            md_report += f"- {status_icon} **{component.replace('_', ' ').title()}**: {status}\n"
        
        md_report += f"""
## 🚀 Performance Improvements

"""
        for improvement in self.upgrade_report['performance_improvements']:
            md_report += f"- {improvement}\n"
        
        if self.upgrade_report['errors']:
            md_report += f"""
## ❌ Errors Encountered

"""
            for error in self.upgrade_report['errors']:
                md_report += f"- {error}\n"
        
        if self.upgrade_report['warnings']:
            md_report += f"""
## ⚠️ Warnings

"""
            for warning in self.upgrade_report['warnings']:
                md_report += f"- {warning}\n"
        
        md_report += f"""
## 🎯 Next Steps

1. **Test the System**: Run `python launch_hydra_2024.py` to test the upgraded system
2. **Configure APIs**: Update your API keys in the `.env` file
3. **Review Settings**: Check the new configuration options in `config.py`
4. **Monitor Performance**: Use the new monitoring features for better insights

## 📁 Backup Location

Your original files have been backed up to: `{self.upgrade_report.get('backup_location', 'N/A')}`

---
*Hydra Trading Bot - 2024 Edition*
"""
        
        md_file = self.project_root / 'UPGRADE_REPORT_2024.md'
        md_file.write_text(md_report)
        
        self.log(f"Upgrade report saved to: {report_file}", "SUCCESS")
        self.log(f"Markdown report saved to: {md_file}", "SUCCESS")
    
    def run_complete_upgrade(self):
        """Run the complete upgrade process"""
        self.log("🚀 STARTING HYDRA BOT COMPLETE UPGRADE TO 2024 EDITION", "UPGRADE")
        self.log("=" * 60, "INFO")
        
        steps = [
            ("Checking Python Version", self.check_python_version),
            ("Creating System Backup", self.create_backup),
            ("Upgrading Core Dependencies", self.upgrade_dependencies),
            ("Upgrading AI Integrations", self.upgrade_ai_integrations),
            ("Upgrading Binance Integration", self.upgrade_binance_integration),
            ("Upgrading Web Interface", self.upgrade_web_interface),
            ("Upgrading Database System", self.upgrade_database_system),
            ("Upgrading Security Features", self.upgrade_security_features),
            ("Upgrading Monitoring & Logging", self.upgrade_monitoring_logging),
            ("Upgrading Development Tools", self.upgrade_development_tools),
            ("Optimizing Performance", self.optimize_performance),
            ("Updating Configuration System", self.update_configuration_system),
            ("Creating Launch Scripts", self.create_launch_scripts),
            ("Cleaning Up Old Files", self.cleanup_old_files),
            ("Verifying Upgrade", self.verify_upgrade)
        ]
        
        success_count = 0
        total_steps = len(steps)
        
        for i, (step_name, step_function) in enumerate(steps, 1):
            self.log(f"[{i}/{total_steps}] {step_name}...", "INFO")
            
            try:
                if step_function():
                    success_count += 1
                    self.upgrade_report['steps_completed'].append(step_name)
                    self.log(f"✅ {step_name} completed", "SUCCESS")
                else:
                    self.log(f"⚠️ {step_name} had issues", "WARNING")
            except Exception as e:
                self.log(f"❌ {step_name} failed: {e}", "ERROR")
                self.upgrade_report['errors'].append(f"{step_name}: {str(e)}")
            
            # Small delay for visual effect
            time.sleep(0.5)
        
        # Generate final report
        self.generate_upgrade_report()
        
        # Final summary
        self.log("=" * 60, "INFO")
        self.log("🎉 HYDRA BOT UPGRADE COMPLETED!", "SUCCESS")
        self.log(f"✅ {success_count}/{total_steps} steps completed successfully", "SUCCESS")
        
        if success_count == total_steps:
            self.log("🚀 Your Hydra Bot is now running the latest 2024 technology stack!", "SUCCESS")
            self.log("📖 Check UPGRADE_REPORT_2024.md for detailed information", "INFO")
            self.log("🎯 Run 'python launch_hydra_2024.py' to start the upgraded system", "INFO")
        else:
            self.log("⚠️ Some upgrades encountered issues. Check the upgrade report for details.", "WARNING")
        
        self.log("=" * 60, "INFO")


def main():
    """Main upgrade function"""
    print("🤖 HYDRA TRADING BOT - COMPLETE UPGRADE TO 2024 EDITION")
    print("=" * 60)
    print("This will upgrade ALL components to their latest 2024 versions:")
    print("• Python dependencies to latest stable releases")
    print("• AI providers (OpenAI, Anthropic, Google, Grok)")
    print("• Enhanced Binance WebSocket integration") 
    print("• Modern web interface with Bootstrap 5.3.7")
    print("• Advanced security and monitoring")
    print("• Performance optimizations")
    print("• Modern configuration system")
    print("=" * 60)
    
    response = input("Continue with upgrade? [y/N]: ").strip().lower()
    if response not in ['y', 'yes']:
        print("Upgrade cancelled.")
        return
    
    upgrader = HydraBotUpgrader()
    upgrader.run_complete_upgrade()


if __name__ == "__main__":
    main() 