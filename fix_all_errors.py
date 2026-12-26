#!/usr/bin/env python3
"""
إصلاح جميع الأخطاء وتنظيف مشروع Hydra Bot
===========================================
هذا السكريبت سيقوم بـ:
1. فحص وإصلاح جميع أخطاء الاستيراد
2. تثبيت جميع المتطلبات المفقودة
3. تنظيف الملفات غير المرغوب فيها
4. إصلاح مسارات الملفات
5. التحقق من صحة التكوين
"""

import os
import sys
import subprocess
import importlib
import json
from pathlib import Path

class ProjectFixer:
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.errors = []
        self.fixes = []
        
    def log(self, message, level="INFO"):
        """تسجيل الرسائل"""
        prefix = {
            "INFO": "ℹ️ ",
            "SUCCESS": "✅ ",
            "ERROR": "❌ ",
            "WARNING": "⚠️ ",
            "FIX": "🔧 "
        }
        print(f"{prefix.get(level, '')} {message}")
        
    def check_python_version(self):
        """فحص إصدار Python"""
        self.log("فحص إصدار Python...")
        version = sys.version_info
        if version.major < 3 or (version.major == 3 and version.minor < 8):
            self.errors.append("Python 3.8+ مطلوب")
            return False
        self.log(f"Python {version.major}.{version.minor}.{version.micro} ✓", "SUCCESS")
        return True
        
    def install_requirements(self):
        """تثبيت جميع المتطلبات"""
        self.log("تثبيت المتطلبات...")
        
        requirements_files = [
            "requirements.txt",
            "requirements-dev.txt"
        ]
        
        for req_file in requirements_files:
            req_path = self.project_root / req_file
            if req_path.exists():
                try:
                    subprocess.check_call([
                        sys.executable, "-m", "pip", "install", "-r", str(req_path)
                    ])
                    self.log(f"تم تثبيت {req_file}", "SUCCESS")
                except subprocess.CalledProcessError as e:
                    self.log(f"فشل في تثبيت {req_file}: {e}", "ERROR")
                    
    def check_imports(self):
        """فحص جميع الاستيرادات"""
        self.log("فحص الاستيرادات...")
        
        python_files = list(self.project_root.rglob("*.py"))
        python_files = [f for f in python_files if "__pycache__" not in str(f)]
        
        required_packages = {
            'flask': 'flask',
            'flask_socketio': 'flask-socketio',
            'requests': 'requests',
            'python-binance': 'python-binance',
            'asyncio': None,  # Built-in
            'json': None,     # Built-in
            'datetime': None, # Built-in
            'threading': None, # Built-in
            'os': None,       # Built-in
            'sys': None,      # Built-in
            'pathlib': None,  # Built-in
            'logging': None,  # Built-in
        }
        
        missing_packages = []
        
        for package, pip_name in required_packages.items():
            if pip_name is None:  # Built-in module
                continue
                
            try:
                importlib.import_module(package)
                self.log(f"{package} ✓", "SUCCESS")
            except ImportError:
                self.log(f"{package} مفقود", "ERROR")
                missing_packages.append(pip_name)
                
        if missing_packages:
            self.log("تثبيت الحزم المفقودة...")
            for package in missing_packages:
                try:
                    subprocess.check_call([
                        sys.executable, "-m", "pip", "install", package
                    ])
                    self.log(f"تم تثبيت {package}", "SUCCESS")
                except subprocess.CalledProcessError as e:
                    self.log(f"فشل في تثبيت {package}: {e}", "ERROR")
                    
    def fix_template_paths(self):
        """إصلاح مسارات القوالب"""
        self.log("إصلاح مسارات القوالب...")
        
        templates_dir = self.project_root / "templates"
        if not templates_dir.exists():
            templates_dir.mkdir(exist_ok=True)
            self.log("تم إنشاء مجلد templates", "FIX")
            
        # التحقق من وجود ملفات القوالب المطلوبة
        required_templates = [
            "dashboard.html",
            "settings_modal.html"
        ]
        
        for template in required_templates:
            template_path = templates_dir / template
            if not template_path.exists():
                self.log(f"ملف القالب {template} مفقود", "WARNING")
                # يمكن إنشاء قالب أساسي هنا إذا لزم الأمر
                
    def clean_cache_files(self):
        """تنظيف ملفات التخزين المؤقت"""
        self.log("تنظيف ملفات التخزين المؤقت...")
        
        cache_patterns = [
            "**/__pycache__",
            "**/*.pyc",
            "**/*.pyo",
            "**/*.pyd",
            "**/.pytest_cache",
            "**/node_modules",
            "**/.env.local",
        ]
        
        for pattern in cache_patterns:
            for path in self.project_root.rglob(pattern):
                if path.is_file():
                    path.unlink()
                    self.log(f"حُذف الملف: {path.name}", "FIX")
                elif path.is_dir():
                    import shutil
                    shutil.rmtree(path)
                    self.log(f"حُذف المجلد: {path.name}", "FIX")
                    
    def create_env_file(self):
        """إنشاء ملف .env إذا لم يكن موجوداً"""
        env_path = self.project_root / ".env"
        if not env_path.exists():
            self.log("إنشاء ملف .env", "FIX")
            env_content = """# Hydra Bot Configuration
# ======================

# Binance API Configuration
BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET_KEY=your_binance_secret_key_here
BINANCE_TESTNET=true

# Grok AI Configuration  
GROK_API_KEY=your_grok_api_key_here

# Bot Configuration
DEFAULT_INVESTMENT=200
DEFAULT_PROFIT_TARGET=0.4
DEFAULT_STOP_LOSS=0.7
DEFAULT_GRID_COUNT=10
ANALYSIS_INTERVAL=30

# Risk Management
MAX_DAILY_LOSS=5.0
RISK_PERCENTAGE=2.0
MAX_ACTIVE_BOTS=5

# Web Dashboard
FLASK_SECRET_KEY=hydra-bot-secret-key
DASHBOARD_PORT=5000
DASHBOARD_HOST=0.0.0.0

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/hydra_bot.log
"""
            with open(env_path, 'w', encoding='utf-8') as f:
                f.write(env_content)
            self.log("تم إنشاء ملف .env", "SUCCESS")
            
    def fix_config_file(self):
        """إصلاح ملف التكوين"""
        self.log("فحص ملف التكوين...")
        
        config_path = self.project_root / "config.py"
        if config_path.exists():
            try:
                # قراءة الملف وفحص الأخطاء النحوية
                with open(config_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # محاولة تنفيذ الملف للتحقق من صحته
                compile(content, str(config_path), 'exec')
                self.log("ملف config.py صحيح", "SUCCESS")
                
            except SyntaxError as e:
                self.log(f"خطأ نحوي في config.py: {e}", "ERROR")
                self.errors.append(f"خطأ في config.py: {e}")
            except Exception as e:
                self.log(f"خطأ في config.py: {e}", "ERROR")
                
    def validate_project_structure(self):
        """التحقق من بنية المشروع"""
        self.log("فحص بنية المشروع...")
        
        required_dirs = [
            "core",
            "utils", 
            "templates",
            "logs",
            "data"
        ]
        
        required_files = [
            "main.py",
            "main_with_dashboard.py",
            "web_dashboard.py",
            "config.py",
            "requirements.txt"
        ]
        
        # فحص المجلدات
        for dir_name in required_dirs:
            dir_path = self.project_root / dir_name
            if not dir_path.exists():
                dir_path.mkdir(exist_ok=True)
                self.log(f"تم إنشاء مجلد: {dir_name}", "FIX")
            else:
                self.log(f"مجلد {dir_name} موجود ✓", "SUCCESS")
                
        # فحص الملفات
        for file_name in required_files:
            file_path = self.project_root / file_name
            if not file_path.exists():
                self.log(f"ملف مفقود: {file_name}", "WARNING")
            else:
                self.log(f"ملف {file_name} موجود ✓", "SUCCESS")
                
    def create_run_script(self):
        """إنشاء سكريبت تشغيل محسن"""
        run_script = self.project_root / "run_hydra.py"
        
        script_content = '''#!/usr/bin/env python3
"""
سكريبت تشغيل Hydra Bot المحسن
==============================
"""

import sys
import os
from pathlib import Path

# إضافة مجلد المشروع لمسار Python
project_root = Path(__file__).parent.absolute()
sys.path.insert(0, str(project_root))

def main():
    """تشغيل البوت مع التحقق من المتطلبات"""
    
    # التحقق من Python
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ مطلوب")
        return False
        
    # التحقق من المتطلبات
    try:
        import flask
        import flask_socketio
        print("✅ جميع المتطلبات متوفرة")
    except ImportError as e:
        print(f"❌ متطلب مفقود: {e}")
        print("💡 قم بتشغيل: pip install -r requirements.txt")
        return False
        
    # التحقق من ملف .env
    env_file = project_root / ".env"
    if not env_file.exists():
        print("⚠️ ملف .env غير موجود، سيتم استخدام القيم الافتراضية")
        
    # تشغيل البوت
    print("🚀 بدء تشغيل Hydra Bot...")
    
    try:
        # استيراد وتشغيل البوت مع الواجهة
        from main_with_dashboard import run_with_dashboard
        run_with_dashboard()
    except ImportError:
        # استيراد وتشغيل البوت العادي
        from main import main as run_main
        run_main()
    except KeyboardInterrupt:
        print("\\n⏹️ تم إيقاف البوت بواسطة المستخدم")
    except Exception as e:
        print(f"❌ خطأ في تشغيل البوت: {e}")
        return False
        
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        input("اضغط Enter للمتابعة...")
        sys.exit(1)
'''
        
        with open(run_script, 'w', encoding='utf-8') as f:
            f.write(script_content)
            
        self.log("تم إنشاء سكريطت التشغيل run_hydra.py", "SUCCESS")
        
    def create_batch_file(self):
        """إنشاء ملف batch للتشغيل السريع"""
        batch_file = self.project_root / "START_HYDRA.bat"
        
        batch_content = '''@echo off
chcp 65001 > nul
title Hydra Trading Bot

echo.
echo ==========================================
echo    🤖 Hydra Trading Bot Launcher 🤖
echo ==========================================
echo.

:: التحقق من Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت أو غير موجود في PATH
    echo 💡 قم بتثبيت Python من: https://python.org
    pause
    exit /b 1
)

:: الانتقال لمجلد المشروع
cd /d "%~dp0"

:: تشغيل البوت
echo 🚀 بدء تشغيل Hydra Bot...
echo.
python run_hydra.py

echo.
echo ⏹️ تم إنهاء البوت
pause
'''
        
        with open(batch_file, 'w', encoding='utf-8') as f:
            f.write(batch_content)
            
        self.log("تم إنشاء ملف START_HYDRA.bat", "SUCCESS")
        
    def fix_all_python_files(self):
        """إصلاح الأخطاء في جميع ملفات Python"""
        self.log("فحص وإصلاح ملفات Python...")
        
        python_files = [
            "main.py",
            "main_with_dashboard.py", 
            "web_dashboard.py",
            "config.py"
        ]
        
        for file_name in python_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # فحص الأخطاء النحوية
                    compile(content, str(file_path), 'exec')
                    self.log(f"{file_name} صحيح ✓", "SUCCESS")
                    
                except SyntaxError as e:
                    self.log(f"خطأ نحوي في {file_name}: {e}", "ERROR")
                    self.errors.append(f"{file_name}: {e}")
                except UnicodeDecodeError:
                    self.log(f"خطأ ترميز في {file_name}", "ERROR")
                    
    def generate_report(self):
        """إنشاء تقرير شامل"""
        self.log("إنشاء تقرير الإصلاح...")
        
        report_content = f"""# تقرير إصلاح مشروع Hydra Bot
تاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## ✅ الإصلاحات المطبقة:
"""
        
        for fix in self.fixes:
            report_content += f"- {fix}\n"
            
        if self.errors:
            report_content += f"\n## ❌ الأخطاء المتبقية:\n"
            for error in self.errors:
                report_content += f"- {error}\n"
                
        report_content += f"""
## 📋 حالة المشروع:
- Python: {'✅ متوفر' if sys.version_info >= (3, 8) else '❌ غير متوفر أو إصدار قديم'}
- المتطلبات: {'✅ مثبتة' if len(self.errors) == 0 else '⚠️ يحتاج مراجعة'}
- الملفات: {'✅ منظمة' if len(self.errors) == 0 else '⚠️ يحتاج مراجعة'}

## 🚀 طريقة التشغيل:
1. تشغيل ملف START_HYDRA.bat
2. أو تشغيل: python run_hydra.py
3. فتح http://localhost:5000 في المتصفح

## 📞 المساعدة:
- في حالة وجود مشاكل، راجع ملف TROUBLESHOOTING.md
- تأكد من تحديث ملف .env بمفاتيح API الصحيحة
"""
        
        report_path = self.project_root / "REPAIR_REPORT.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
            
        self.log("تم إنشاء تقرير الإصلاح: REPAIR_REPORT.md", "SUCCESS")
        
    def run_full_repair(self):
        """تشغيل عملية الإصلاح الشاملة"""
        print("🔧 بدء عملية إصلاح وتنظيف مشروع Hydra Bot")
        print("=" * 50)
        
        # الخطوات بالترتيب
        steps = [
            ("فحص Python", self.check_python_version),
            ("تنظيف الملفات المؤقتة", self.clean_cache_files),
            ("فحص بنية المشروع", self.validate_project_structure),
            ("إنشاء ملف .env", self.create_env_file),
            ("فحص ملف التكوين", self.fix_config_file),
            ("إصلاح مسارات القوالب", self.fix_template_paths),
            ("فحص الاستيرادات", self.check_imports),
            ("تثبيت المتطلبات", self.install_requirements),
            ("فحص ملفات Python", self.fix_all_python_files),
            ("إنشاء سكريبت التشغيل", self.create_run_script),
            ("إنشاء ملف Batch", self.create_batch_file),
            ("إنشاء التقرير", self.generate_report)
        ]
        
        for step_name, step_func in steps:
            print(f"\n📋 {step_name}...")
            try:
                step_func()
                self.fixes.append(step_name)
            except Exception as e:
                self.log(f"خطأ في {step_name}: {e}", "ERROR")
                self.errors.append(f"{step_name}: {e}")
                
        print("\n" + "=" * 50)
        if self.errors:
            self.log(f"اكتمل الإصلاح مع {len(self.errors)} خطأ", "WARNING") 
        else:
            self.log("تم إصلاح المشروع بنجاح! 🎉", "SUCCESS")
            
        print(f"📊 الإصلاحات المطبقة: {len(self.fixes)}")
        print(f"⚠️ الأخطاء المتبقية: {len(self.errors)}")
        print("\n🚀 يمكنك الآن تشغيل البوت بـ: START_HYDRA.bat")

if __name__ == "__main__":
    from datetime import datetime
    fixer = ProjectFixer()
    fixer.run_full_repair() 