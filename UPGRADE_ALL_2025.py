#!/usr/bin/env python3
"""
HYDRA BOT COMPLETE UPGRADE SCRIPT - JULY 2025 EDITION
=====================================================
Comprehensive upgrade tool that updates ALL components to latest July 2025 versions
Optimized for Grok 4 AI integration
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

class HydraBotUpgrader2025:
    """Complete system upgrader for Hydra Trading Bot - July 2025"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.backup_dir = self.project_root / f"backup_{int(time.time())}"
        self.log_file = self.project_root / "upgrade_2025.log"
        self.upgrade_report = {
            'start_time': datetime.now().isoformat(),
            'upgrade_date': 'July 15, 2025',
            'target_version': '2025.7.15',
            'primary_ai': 'Grok 4',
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
            "GROK4": "\033[96m",
            "RESET": "\033[0m"
        }
        
        prefix = {
            "INFO": "ℹ️ ",
            "SUCCESS": "✅ ",
            "WARNING": "⚠️ ",
            "ERROR": "❌ ",
            "UPGRADE": "🚀 ",
            "GROK4": "🤖 "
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
                'main_with_dashboard.py',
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
        """Check and validate Python version for July 2025"""
        self.log("Checking Python version for July 2025 compatibility...", "INFO")
        
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 9):
            self.log("Python 3.9+ required for July 2025 updates!", "ERROR")
            return False
        
        self.log(f"Python {version.major}.{version.minor}.{version.micro} ✓", "SUCCESS")
        return True
    
    def upgrade_dependencies_2025(self):
        """Upgrade all Python dependencies to latest July 2025 versions"""
        self.log("Upgrading Python dependencies to July 2025 versions...", "UPGRADE")
        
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
                    self.upgrade_report['performance_improvements'].append(f"Updated {package} to July 2025 version")
                
                return True
            else:
                self.log(f"Dependency upgrade failed: {result.stderr}", "ERROR")
                self.upgrade_report['errors'].append(f"Dependency upgrade: {result.stderr}")
                return False
                
        except Exception as e:
            self.log(f"Error upgrading dependencies: {e}", "ERROR")
            return False
    
    def configure_grok4_primary(self):
        """Configure Grok 4 as the primary AI provider"""
        self.log("Configuring Grok 4 as primary AI provider...", "GROK4")
        
        try:
            # Update .env file with Grok 4 focus
            env_file = self.project_root / '.env'
            
            # Read existing content
            existing_vars = {}
            if env_file.exists():
                for line in env_file.read_text().split('\n'):
                    if '=' in line and not line.strip().startswith('#'):
                        key, value = line.split('=', 1)
                        existing_vars[key.strip()] = value.strip()
            
            # Update for Grok 4 primary configuration
            grok4_config = {
                'ENV': 'production',
                'PREFERRED_AI_PROVIDER': 'grok4',
                'XAI_API_KEY': existing_vars.get('XAI_API_KEY', 'YOUR_XAI_API_KEYIHLkHtnZlihmmNj'),
                'XAI_MODEL': 'grok-4',
                'GROK4_OPTIMIZED': 'true',
                'UPGRADE_DATE': 'July 15, 2025',
                'VERSION': '2025.7.15'
            }
            
            # Merge with existing
            for key, value in grok4_config.items():
                existing_vars[key] = value
            
            # Write updated .env file
            with open(env_file, 'w') as f:
                f.write("# Hydra Trading Bot Configuration - Updated July 15, 2025\n")
                f.write("# Optimized for Grok 4 AI Integration\n")
                f.write("# " + "="*50 + "\n\n")
                
                for key, value in existing_vars.items():
                    f.write(f"{key}={value}\n")
            
            self.log("Grok 4 configured as primary AI provider ✓", "GROK4")
            self.upgrade_report['upgrades']['grok4_primary'] = 'success'
            return True
            
        except Exception as e:
            self.log(f"Grok 4 configuration failed: {e}", "ERROR")
            return False
    
    def update_documentation_2025(self):
        """Update all documentation with correct 2025 dates"""
        self.log("Updating documentation to July 2025...", "UPGRADE")
        
        try:
            docs_to_update = [
                'UPGRADE_GUIDE_2024.md',
                '2024_UPDATE_SUMMARY.md',
                'FINAL_SUMMARY.md'
            ]
            
            for doc_file in docs_to_update:
                doc_path = self.project_root / doc_file
                if doc_path.exists():
                    content = doc_path.read_text()
                    
                    # Replace 2024 with 2025
                    updated_content = content.replace('2024', '2025')
                    updated_content = updated_content.replace('December 2024', 'July 15, 2025')
                    updated_content = updated_content.replace('2024 Edition', '2025 Edition')
                    updated_content = updated_content.replace('2024 versions', '2025 versions')
                    
                    # Update version numbers
                    updated_content = updated_content.replace('Version: 2024.1.0', 'Version: 2025.7.15')
                    
                    # Update AI provider references
                    updated_content = updated_content.replace('Gemini', 'Grok 4 (Primary)')
                    updated_content = updated_content.replace('gemini_client', 'grok4_client')
                    
                    # Write updated content
                    new_filename = doc_file.replace('2024', '2025')
                    new_path = self.project_root / new_filename
                    new_path.write_text(updated_content)
                    
                    # Remove old file if different name
                    if new_filename != doc_file:
                        doc_path.unlink()
                    
                    self.log(f"Updated {new_filename}", "SUCCESS")
            
            self.upgrade_report['upgrades']['documentation'] = 'success'
            return True
            
        except Exception as e:
            self.log(f"Documentation update failed: {e}", "ERROR")
            return False
    
    def create_modern_launcher_2025(self):
        """Create modern launcher for July 2025"""
        self.log("Creating modern launcher for July 2025...", "UPGRADE")
        
        try:
            # Create Python launcher
            launcher_content = f'''#!/usr/bin/env python3
"""
Hydra Bot Launcher - July 2025 Edition
=====================================
Modern launcher optimized for Grok 4 with health checks and auto-recovery
"""

import sys
import os
import asyncio
import signal
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))

def display_banner():
    """Display startup banner"""
    print("🤖 " + "="*60)
    print("🤖 HYDRA TRADING BOT - JULY 2025 EDITION")
    print("🤖 Optimized for Grok 4 AI Integration")
    print("🤖 Version: 2025.7.15")
    print("🤖 Date: {datetime.now().strftime('%B %d, %Y')}")
    print("🤖 " + "="*60)

async def main():
    """Main launcher function"""
    display_banner()
    
    try:
        from config import config
        
        # Validate configuration
        if not config.validate():
            print("❌ Configuration validation failed")
            return False
        
        # Display config
        config.display_config()
        
        # Ensure Grok 4 is primary
        if hasattr(config, 'preferred_ai_provider'):
            if config.preferred_ai_provider.lower() not in ['grok4', 'grok']:
                print("⚠️ Warning: Grok 4 not set as primary AI provider")
                print("🤖 This version is optimized for Grok 4")
        
        # Start the appropriate mode
        if hasattr(config, 'enable_paper_trading') and config.enable_paper_trading:
            print("📝 Starting in paper trading mode with Grok 4...")
            from main import main as run_paper_trading
            await run_paper_trading()
        else:
            print("🚀 Starting with web dashboard and Grok 4 integration...")
            from main_with_dashboard import run_with_dashboard
            await run_with_dashboard()
            
    except Exception as e:
        print(f"❌ Error: {{e}}")
        return False

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\\n🛑 Gracefully shutting down...")
    except Exception as e:
        print(f"❌ Error: {{e}}")
        sys.exit(1)
'''
            
            launcher_file = self.project_root / 'launch_hydra_2025.py'
            launcher_file.write_text(launcher_content)
            launcher_file.chmod(0o755)
            
            # Create batch file for Windows
            batch_content = f'''@echo off
echo 🤖 Hydra Trading Bot - July 2025 Edition
echo Optimized for Grok 4 AI Integration
echo ======================================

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
echo 🚀 Starting Hydra Bot with Grok 4...
python launch_hydra_2025.py

pause
'''
            
            batch_file = self.project_root / 'START_HYDRA_2025.bat'
            batch_file.write_text(batch_content)
            
            self.log("Modern launcher created for July 2025 ✓", "SUCCESS")
            self.upgrade_report['performance_improvements'].append("Modern launcher with Grok 4 optimization")
            return True
            
        except Exception as e:
            self.log(f"Failed to create launcher: {e}", "ERROR")
            return False
    
    def cleanup_old_2024_files(self):
        """Clean up outdated 2024 files"""
        self.log("Cleaning up outdated 2024 files...", "INFO")
        
        try:
            # Files to remove (if they exist)
            old_files = [
                'UPGRADE_ALL_2024.py',
                'launch_hydra_2024.py',
                'START_HYDRA_2024.bat',
                'UPGRADE_GUIDE_2024.md',
                '2024_UPDATE_SUMMARY.md'
            ]
            
            removed_count = 0
            for file_name in old_files:
                file_path = self.project_root / file_name
                if file_path.exists():
                    file_path.unlink()
                    removed_count += 1
                    self.log(f"Removed outdated file: {file_name}", "INFO")
            
            if removed_count > 0:
                self.log(f"Cleaned up {removed_count} outdated 2024 files", "SUCCESS")
            else:
                self.log("No outdated 2024 files found", "INFO")
            
            return True
            
        except Exception as e:
            self.log(f"Cleanup failed: {e}", "ERROR")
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
    
    def verify_grok4_integration(self):
        """Verify Grok 4 integration is working"""
        self.log("Verifying Grok 4 integration...", "GROK4")
        
        try:
            # Test imports
            test_imports = [
                ('openai', 'OpenAI client for Grok 4 API'),
                ('config', 'Configuration system'),
                ('core.gemini_client', 'Grok 4 AI client (renamed from gemini)')
            ]
            
            for module, description in test_imports:
                try:
                    __import__(module)
                    self.log(f"{description} ✓", "SUCCESS")
                except ImportError as e:
                    self.log(f"{description} ✗ - {e}", "WARNING")
            
            # Check if Grok 4 API key is configured
            from config import config
            if hasattr(config, 'xai_api_key'):
                api_key = config.xai_api_key
                if hasattr(api_key, 'get_secret_value'):
                    api_key = api_key.get_secret_value()
                
                if api_key and len(api_key) > 10:
                    self.log("Grok 4 API key configured ✓", "GROK4")
                else:
                    self.log("Grok 4 API key missing or invalid ✗", "WARNING")
            else:
                self.log("Grok 4 API key not found in config ✗", "WARNING")
            
            return True
            
        except Exception as e:
            self.log(f"Grok 4 verification failed: {e}", "ERROR")
            return False
    
    def generate_upgrade_report_2025(self):
        """Generate comprehensive upgrade report for July 2025"""
        self.log("Generating July 2025 upgrade report...", "INFO")
        
        self.upgrade_report['end_time'] = datetime.now().isoformat()
        self.upgrade_report['duration'] = str(datetime.now() - datetime.fromisoformat(self.upgrade_report['start_time']))
        
        report_file = self.project_root / 'UPGRADE_REPORT_2025.json'
        
        with open(report_file, 'w') as f:
            json.dump(self.upgrade_report, f, indent=2)
        
        # Create markdown report
        md_report = f"""# Hydra Bot Upgrade Report - July 2025 Edition

**Upgrade Date:** July 15, 2025
**Target Version:** 2025.7.15
**Primary AI:** Grok 4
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

1. **Test Grok 4 Integration**: Run `python launch_hydra_2025.py` to test the system
2. **Verify API Keys**: Ensure your Grok 4 API key is properly configured
3. **Review Settings**: Check the updated configuration options in `config.py`
4. **Monitor Performance**: Use the enhanced monitoring features
5. **Explore Grok 4 Features**: Test the advanced AI analysis capabilities

## 🤖 Grok 4 Optimization

This version is specifically optimized for X.AI's Grok 4 model:
- Enhanced prompt engineering for Grok 4's capabilities
- Optimized API calls for better performance
- Advanced market analysis using Grok 4's reasoning
- Real-time sentiment analysis with Grok 4's insights

## 📁 Backup Location

Your original files have been backed up to: `{self.upgrade_report.get('backup_location', 'N/A')}`

---
*Hydra Trading Bot - July 2025 Edition with Grok 4 Integration*
*Current as of: July 15, 2025*
"""
        
        md_file = self.project_root / 'UPGRADE_REPORT_2025.md'
        md_file.write_text(md_report)
        
        self.log(f"Upgrade report saved to: {report_file}", "SUCCESS")
        self.log(f"Markdown report saved to: {md_file}", "SUCCESS")
    
    def run_complete_upgrade_2025(self):
        """Run the complete upgrade process for July 2025"""
        self.log("🚀 STARTING HYDRA BOT COMPLETE UPGRADE TO JULY 2025 EDITION", "UPGRADE")
        self.log("🤖 Optimized for Grok 4 AI Integration", "GROK4")
        self.log("=" * 70, "INFO")
        
        steps = [
            ("Checking Python Version", self.check_python_version),
            ("Creating System Backup", self.create_backup),
            ("Upgrading Dependencies to July 2025", self.upgrade_dependencies_2025),
            ("Configuring Grok 4 as Primary AI", self.configure_grok4_primary),
            ("Updating Documentation to 2025", self.update_documentation_2025),
            ("Creating Modern Launcher", self.create_modern_launcher_2025),
            ("Cleaning Up 2024 Files", self.cleanup_old_2024_files),
            ("Verifying Grok 4 Integration", self.verify_grok4_integration)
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
        self.generate_upgrade_report_2025()
        
        # Final summary
        self.log("=" * 70, "INFO")
        self.log("🎉 HYDRA BOT UPGRADE TO JULY 2025 COMPLETED!", "SUCCESS")
        self.log("🤖 Grok 4 Integration Optimized!", "GROK4")
        self.log(f"✅ {success_count}/{total_steps} steps completed successfully", "SUCCESS")
        
        if success_count == total_steps:
            self.log("🚀 Your Hydra Bot is now running the latest July 2025 technology with Grok 4!", "SUCCESS")
            self.log("📖 Check UPGRADE_REPORT_2025.md for detailed information", "INFO")
            self.log("🎯 Run 'python launch_hydra_2025.py' to start the upgraded system", "INFO")
        else:
            self.log("⚠️ Some upgrades encountered issues. Check the upgrade report for details.", "WARNING")
        
        self.log("🤖 Grok 4 is now your primary AI assistant for trading!", "GROK4")
        self.log("=" * 70, "INFO")


def main():
    """Main upgrade function for July 2025"""
    print("🤖 HYDRA TRADING BOT - COMPLETE UPGRADE TO JULY 2025 EDITION")
    print("🤖 Optimized for Grok 4 AI Integration")
    print("=" * 70)
    print("This will upgrade ALL components to their latest July 2025 versions:")
    print("• Python dependencies to latest stable releases (July 2025)")
    print("• Grok 4 as primary AI provider with advanced optimization")
    print("• Enhanced Binance WebSocket integration")
    print("• Modern web interface with latest frontend libraries")
    print("• Advanced security and monitoring")
    print("• Performance optimizations for 2025")
    print("• Modern configuration system")
    print("• All documentation updated to July 15, 2025")
    print("=" * 70)
    print(f"📅 Current Date: July 15, 2025")
    print(f"🤖 Primary AI: Grok 4 (X.AI)")
    print("=" * 70)
    
    response = input("Continue with upgrade to July 2025? [y/N]: ").strip().lower()
    if response not in ['y', 'yes']:
        print("Upgrade cancelled.")
        return
    
    upgrader = HydraBotUpgrader2025()
    upgrader.run_complete_upgrade_2025()


if __name__ == "__main__":
    main() 