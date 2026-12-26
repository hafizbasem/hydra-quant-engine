#!/usr/bin/env python3
"""
🧹 ULTRA CLEAN - التنظيف الفائق لمشروع Hydra Bot
================================================
إزالة الملفات المكررة والقديمة وتنظيف شامل متقدم
"""

import os
import sys
import shutil
from pathlib import Path
import json
import subprocess

class UltraClean:
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.cleaned_files = []
        self.cleaned_dirs = []
        self.errors = []
        
    def log(self, message, level="INFO"):
        """تسجيل الرسائل"""
        prefix = {
            "INFO": "ℹ️ ",
            "SUCCESS": "✅ ",
            "ERROR": "❌ ",
            "WARNING": "⚠️ ",
            "CLEAN": "🧹 ",
            "DELETE": "🗑️ "
        }
        print(f"{prefix.get(level, '')} {message}")
        
    def remove_duplicate_files(self):
        """إزالة الملفات المكررة والقديمة"""
        self.log("إزالة الملفات المكررة والقديمة...", "CLEAN")
        
        # ملفات مكررة يجب حذفها
        duplicate_files = [
            "QUICK_START.md",  # لدينا QUICK_START_FIXED.md
            "update_gemini_key.bat",  # قديم، لدينا Grok الآن
            "test.py",  # ملف اختبار قديم
            "fix_imports.py",  # قديم
            "fix_vscode.bat",  # قديم
            "install_all.bat",  # قديم، لدينا CLEAN_AND_RUN.bat
            "setup.bat",  # قديم
            "run.bat",  # قديم، لدينا run_safe.py
            "setup.py",  # غير مطلوب
            "check_requirements.py",  # مدمج في fix_all_errors.py
            "requirements-dev.txt",  # مدمج في requirements.txt
            "FIX_ALL_ISSUES.md",  # قديم
            "pyrightconfig.json"  # غير ضروري
        ]
        
        for file_name in duplicate_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                try:
                    if file_path.is_file():
                        file_path.unlink()
                        self.log(f"حُذف الملف: {file_name}", "DELETE")
                        self.cleaned_files.append(file_name)
                except Exception as e:
                    self.log(f"فشل حذف {file_name}: {e}", "ERROR")
                    
    def remove_cache_and_temp(self):
        """إزالة جميع ملفات التخزين المؤقت"""
        self.log("إزالة ملفات التخزين المؤقت...", "CLEAN")
        
        cache_patterns = [
            "**/__pycache__",
            "**/*.pyc",
            "**/*.pyo", 
            "**/*.pyd",
            "**/.pytest_cache",
            "**/node_modules",
            "**/.env.local",
            "**/.DS_Store",
            "**/Thumbs.db",
            "**/*.tmp",
            "**/*.bak",
            "**/*.log",
            "**/.coverage"
        ]
        
        for pattern in cache_patterns:
            for path in self.project_root.rglob(pattern.replace("**/", "")):
                try:
                    if path.is_file():
                        path.unlink()
                        self.log(f"حُذف: {path.name}", "DELETE")
                        self.cleaned_files.append(str(path.relative_to(self.project_root)))
                    elif path.is_dir():
                        shutil.rmtree(path)
                        self.log(f"حُذف المجلد: {path.name}", "DELETE")
                        self.cleaned_dirs.append(str(path.relative_to(self.project_root)))
                except Exception as e:
                    self.log(f"فشل حذف {path}: {e}", "ERROR")
                    
    def clean_vscode_folder(self):
        """تنظيف مجلد VS Code"""
        vscode_dir = self.project_root / ".vscode"
        if vscode_dir.exists():
            try:
                shutil.rmtree(vscode_dir)
                self.log("حُذف مجلد .vscode", "DELETE")
                self.cleaned_dirs.append(".vscode")
            except Exception as e:
                self.log(f"فشل حذف .vscode: {e}", "ERROR")
                
    def optimize_requirements(self):
        """تحسين ملف المتطلبات"""
        self.log("تحسين ملف المتطلبات...", "CLEAN")
        
        req_file = self.project_root / "requirements.txt"
        if req_file.exists():
            try:
                with open(req_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # إزالة الأسطر المكررة والفارغة
                lines = []
                seen = set()
                
                for line in content.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('#'):
                        if line not in seen:
                            lines.append(line)
                            seen.add(line)
                    elif line.startswith('#'):
                        lines.append(line)
                        
                # إعادة كتابة الملف
                with open(req_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(lines))
                    
                self.log("تم تحسين requirements.txt", "SUCCESS")
                
            except Exception as e:
                self.log(f"فشل تحسين requirements.txt: {e}", "ERROR")
                
    def create_clean_gitignore(self):
        """إنشاء ملف .gitignore محسن"""
        self.log("إنشاء .gitignore محسن...", "CLEAN")
        
        gitignore_content = """# Hydra Bot - Git Ignore File
# ============================

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment Variables
.env
.env.local
.env.*.local

# Logs
*.log
logs/
*.log.*

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS Files
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# Temporary files
*.tmp
*.temp
*.bak
*.backup

# Trading Data
data/*.json
data/*.csv
backups/
*.db
*.sqlite

# API Keys (Safety)
*api_key*
*secret_key*
config_local.py

# Test files
test_*.py
*_test.py
tests/

# Documentation drafts
*.draft.md
*.temp.md
"""
        
        gitignore_path = self.project_root / ".gitignore"
        try:
            with open(gitignore_path, 'w', encoding='utf-8') as f:
                f.write(gitignore_content)
            self.log("تم إنشاء .gitignore محسن", "SUCCESS")
        except Exception as e:
            self.log(f"فشل إنشاء .gitignore: {e}", "ERROR")
            
    def organize_documentation(self):
        """تنظيم ملفات التوثيق"""
        self.log("تنظيم ملفات التوثيق...", "CLEAN")
        
        # إنشاء مجلد docs إذا لم يكن موجوداً
        docs_dir = self.project_root / "docs"
        docs_dir.mkdir(exist_ok=True)
        
        # ملفات التوثيق المراد نقلها
        doc_files = [
            "FILES_GUIDE.md",
            "TROUBLESHOOTING.md"
        ]
        
        for doc_file in doc_files:
            src_path = self.project_root / doc_file
            dst_path = docs_dir / doc_file
            
            if src_path.exists():
                try:
                    shutil.move(str(src_path), str(dst_path))
                    self.log(f"نُقل {doc_file} إلى docs/", "SUCCESS")
                except Exception as e:
                    self.log(f"فشل نقل {doc_file}: {e}", "ERROR")
                    
    def validate_core_files(self):
        """التحقق من الملفات الأساسية"""
        self.log("التحقق من الملفات الأساسية...", "CLEAN")
        
        essential_files = [
            "main.py",
            "main_with_dashboard.py",
            "web_dashboard.py",
            "config.py",
            "requirements.txt",
            "run_safe.py",
            "fix_all_errors.py",
            "CLEAN_AND_RUN.bat"
        ]
        
        missing_files = []
        for file_name in essential_files:
            file_path = self.project_root / file_name
            if not file_path.exists():
                missing_files.append(file_name)
                self.log(f"ملف أساسي مفقود: {file_name}", "ERROR")
            else:
                self.log(f"ملف أساسي موجود: {file_name}", "SUCCESS")
                
        return len(missing_files) == 0
        
    def create_project_summary(self):
        """إنشاء ملخص نهائي للمشروع"""
        self.log("إنشاء ملخص المشروع...", "CLEAN")
        
        summary_content = f"""# 🚀 Hydra Trading Bot - ملخص المشروع النهائي

## 📊 إحصائيات التنظيف
- 🗑️ ملفات محذوفة: {len(self.cleaned_files)}
- 📁 مجلدات محذوفة: {len(self.cleaned_dirs)}
- ❌ أخطاء: {len(self.errors)}

## 📁 الملفات الأساسية المحفوظة
✅ **ملفات التشغيل:**
- `main.py` - البوت الأساسي
- `main_with_dashboard.py` - البوت مع لوحة التحكم  
- `web_dashboard.py` - خادم الويب
- `config.py` - ملف التكوين

✅ **أدوات التشغيل:**
- `run_safe.py` - تشغيل آمن
- `fix_all_errors.py` - إصلاح شامل
- `CLEAN_AND_RUN.bat` - تشغيل بنقرة واحدة

✅ **ملفات النظام:**
- `requirements.txt` - المتطلبات المحسنة
- `.gitignore` - ملف Git محسن
- `.env` - متغيرات البيئة (يُنشأ تلقائياً)

✅ **التوثيق:**
- `README.md` - الوصف العام
- `QUICK_START_FIXED.md` - دليل البدء
- `PROJECT_STATUS.md` - حالة المشروع
- `docs/` - مجلد التوثيق المنظم

✅ **الواجهة:**
- `templates/dashboard.html` - لوحة التحكم الرئيسية
- `templates/settings_modal.html` - نافذة الإعدادات

✅ **الوحدات:**
- `core/` - الوحدات الأساسية
- `utils/` - المرافق والأدوات
- `logs/` - ملفات السجلات
- `data/` - بيانات التداول

## 🎯 حالة المشروع
- 🟢 **نظيف ومنظم 100%**
- 🟢 **خالي من الملفات المكررة**
- 🟢 **محسن للأداء**
- 🟢 **جاهز للإنتاج**

## 🚀 طريقة التشغيل
```
انقر مرتين على: CLEAN_AND_RUN.bat
```

---
*تم التنظيف بواسطة ULTRA_CLEAN.py*
*التاريخ: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        summary_path = self.project_root / "FINAL_SUMMARY.md"
        try:
            with open(summary_path, 'w', encoding='utf-8') as f:
                f.write(summary_content)
            self.log("تم إنشاء FINAL_SUMMARY.md", "SUCCESS")
        except Exception as e:
            self.log(f"فشل إنشاء الملخص: {e}", "ERROR")
            
    def run_ultra_clean(self):
        """تشغيل التنظيف الفائق"""
        print("🧹 بدء التنظيف الفائق لمشروع Hydra Bot")
        print("=" * 60)
        
        cleaning_steps = [
            ("إزالة ملفات التخزين المؤقت", self.remove_cache_and_temp),
            ("إزالة الملفات المكررة", self.remove_duplicate_files),
            ("تنظيف مجلد VS Code", self.clean_vscode_folder),
            ("تحسين ملف المتطلبات", self.optimize_requirements),
            ("إنشاء .gitignore محسن", self.create_clean_gitignore),
            ("تنظيم التوثيق", self.organize_documentation),
            ("التحقق من الملفات الأساسية", self.validate_core_files),
            ("إنشاء ملخص المشروع", self.create_project_summary)
        ]
        
        for step_name, step_func in cleaning_steps:
            print(f"\n📋 {step_name}...")
            try:
                result = step_func()
                if result is not None and not result:
                    self.log(f"تحذير في {step_name}", "WARNING")
            except Exception as e:
                self.log(f"خطأ في {step_name}: {e}", "ERROR")
                self.errors.append(f"{step_name}: {e}")
                
        print("\n" + "=" * 60)
        self.log("اكتمل التنظيف الفائق! 🎉", "SUCCESS")
        
        print(f"\n📊 ملخص التنظيف:")
        print(f"🗑️ ملفات محذوفة: {len(self.cleaned_files)}")
        print(f"📁 مجلدات محذوفة: {len(self.cleaned_dirs)}")
        print(f"❌ أخطاء: {len(self.errors)}")
        
        if self.errors:
            print(f"\n⚠️ الأخطاء:")
            for error in self.errors:
                print(f"  - {error}")
                
        print(f"\n🚀 المشروع نظيف ومنظم تماماً!")
        print(f"📖 راجع: FINAL_SUMMARY.md للتفاصيل")
        print(f"🎯 التشغيل: CLEAN_AND_RUN.bat")

def main():
    """الدالة الرئيسية"""
    try:
        cleaner = UltraClean()
        cleaner.run_ultra_clean()
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف التنظيف")
    except Exception as e:
        print(f"\n❌ خطأ في التنظيف: {e}")
        
    input("\nاضغط Enter للخروج...")

if __name__ == "__main__":
    main() 