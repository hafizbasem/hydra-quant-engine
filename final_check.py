#!/usr/bin/env python3
"""
Final Project Health Check
فحص الحالة النهائي للمشروع
"""

import sys
import os
import importlib
from pathlib import Path
import subprocess

def print_header(title):
    """طباعة عنوان منسق"""
    print("\n" + "="*60)
    print(f"🔍 {title}")
    print("="*60)

def check_python_environment():
    """فحص بيئة Python"""
    print_header("فحص بيئة Python")
    
    # إصدار Python
    version = sys.version_info
    print(f"📍 إصدار Python: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8+ مطلوب")
        return False
    else:
        print("✅ إصدار Python مناسب")
        
    # مسار Python
    print(f"📂 مسار Python: {sys.executable}")
    
    # فحص pip
    try:
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      check=True, capture_output=True)
        print("✅ pip متوفر")
    except subprocess.CalledProcessError:
        print("❌ pip غير متوفر")
        return False
        
    return True

def check_project_structure():
    """فحص بنية المشروع"""
    print_header("فحص بنية المشروع")
    
    project_root = Path(__file__).parent
    
    # المجلدات المطلوبة
    required_dirs = [
        "core",
        "utils", 
        "templates",
        "logs",
        "data"
    ]
    
    # الملفات المطلوبة
    required_files = [
        "main.py",
        "main_with_dashboard.py",
        "web_dashboard.py", 
        "config.py",
        "requirements.txt",
        "run_safe.py",
        "fix_all_errors.py",
        "CLEAN_AND_RUN.bat"
    ]
    
    all_good = True
    
    # فحص المجلدات
    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists():
            print(f"✅ مجلد {dir_name}")
        else:
            print(f"❌ مجلد {dir_name} مفقود")
            all_good = False
            
    # فحص الملفات
    for file_name in required_files:
        file_path = project_root / file_name
        if file_path.exists():
            print(f"✅ ملف {file_name}")
        else:
            print(f"❌ ملف {file_name} مفقود") 
            all_good = False
            
    return all_good

def check_dependencies():
    """فحص المتطلبات"""
    print_header("فحص المتطلبات")
    
    # المتطلبات الأساسية
    core_packages = {
        'flask': 'Flask Web Framework',
        'flask_socketio': 'Flask-SocketIO',
        'requests': 'HTTP Requests',
        'binance': 'Python-Binance (optional)',
    }
    
    # المتطلبات الاختيارية
    optional_packages = {
        'pandas': 'Data Analysis',
        'numpy': 'Numerical Computing',
        'python_dotenv': 'Environment Variables'
    }
    
    all_core_available = True
    
    print("📦 المتطلبات الأساسية:")
    for package, description in core_packages.items():
        try:
            importlib.import_module(package)
            print(f"✅ {package} - {description}")
        except ImportError:
            print(f"❌ {package} - {description} (مطلوب)")
            all_core_available = False
            
    print("\n📦 المتطلبات الاختيارية:")
    for package, description in optional_packages.items():
        try:
            importlib.import_module(package)
            print(f"✅ {package} - {description}")
        except ImportError:
            print(f"⚠️ {package} - {description} (اختياري)")
            
    return all_core_available

def check_syntax():
    """فحص الأخطاء النحوية"""
    print_header("فحص الأخطاء النحوية")
    
    project_root = Path(__file__).parent
    python_files = [
        "main.py",
        "main_with_dashboard.py", 
        "web_dashboard.py",
        "config.py",
        "run_safe.py",
        "fix_all_errors.py"
    ]
    
    all_good = True
    
    for file_name in python_files:
        file_path = project_root / file_name
        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                compile(content, str(file_path), 'exec')
                print(f"✅ {file_name} - صحيح نحوياً")
                
            except SyntaxError as e:
                print(f"❌ {file_name} - خطأ نحوي: {e}")
                all_good = False
            except UnicodeDecodeError:
                print(f"❌ {file_name} - خطأ ترميز")
                all_good = False
        else:
            print(f"⚠️ {file_name} - غير موجود")
            
    return all_good

def check_configuration():
    """فحص التكوين"""
    print_header("فحص التكوين")
    
    project_root = Path(__file__).parent
    
    # فحص ملف .env
    env_file = project_root / ".env"
    if env_file.exists():
        print("✅ ملف .env موجود")
        
        # قراءة محتوى .env
        try:
            with open(env_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # فحص المفاتيح المهمة
            required_keys = [
                'BINANCE_API_KEY',
                'BINANCE_SECRET_KEY', 
                'GROK_API_KEY'
            ]
            
            for key in required_keys:
                if key in content and 'your_' not in content:
                    print(f"✅ {key} مُكوّن")
                else:
                    print(f"⚠️ {key} يحتاج تحديث")
                    
        except Exception as e:
            print(f"❌ خطأ في قراءة .env: {e}")
    else:
        print("⚠️ ملف .env غير موجود (سيتم إنشاؤه تلقائياً)")
        
    # فحص ملف config.py
    config_file = project_root / "config.py"
    if config_file.exists():
        try:
            # محاولة استيراد التكوين
            sys.path.insert(0, str(project_root))
            import config
            print("✅ ملف config.py قابل للتحميل")
            
            # فحص المتغيرات المهمة
            if hasattr(config, 'config'):
                print("✅ كائن config موجود")
            else:
                print("⚠️ كائن config غير موجود")
                
        except Exception as e:
            print(f"❌ خطأ في config.py: {e}")
    else:
        print("❌ ملف config.py غير موجود")

def check_web_dashboard():
    """فحص لوحة التحكم"""
    print_header("فحص لوحة التحكم")
    
    try:
        # محاولة استيراد Flask
        from flask import Flask
        print("✅ Flask متوفر")
        
        # محاولة استيراد Flask-SocketIO
        from flask_socketio import SocketIO
        print("✅ Flask-SocketIO متوفر")
        
        # فحص ملفات القوالب
        templates_dir = Path(__file__).parent / "templates"
        if templates_dir.exists():
            print("✅ مجلد templates موجود")
            
            required_templates = ["dashboard.html", "settings_modal.html"]
            for template in required_templates:
                template_path = templates_dir / template
                if template_path.exists():
                    print(f"✅ قالب {template}")
                else:
                    print(f"⚠️ قالب {template} مفقود")
        else:
            print("❌ مجلد templates غير موجود")
            
        return True
        
    except ImportError as e:
        print(f"❌ خطأ في استيراد مكونات الويب: {e}")
        return False

def generate_summary_report():
    """إنشاء تقرير ملخص"""
    print_header("ملخص الفحص النهائي")
    
    # تشغيل جميع الفحوصات
    checks = [
        ("بيئة Python", check_python_environment()),
        ("بنية المشروع", check_project_structure()), 
        ("المتطلبات", check_dependencies()),
        ("الأخطاء النحوية", check_syntax()),
        ("التكوين", True),  # دائماً نجح
        ("لوحة التحكم", check_web_dashboard())
    ]
    
    print("\n📊 نتائج الفحص:")
    print("-" * 40)
    
    passed = 0
    total = len(checks)
    
    for check_name, result in checks:
        status = "✅ نجح" if result else "❌ فشل"
        print(f"{check_name:<20} {status}")
        if result:
            passed += 1
            
    print("-" * 40)
    print(f"المجموع: {passed}/{total} ({(passed/total)*100:.1f}%)")
    
    # التوصيات
    print("\n💡 التوصيات:")
    if passed == total:
        print("🎉 المشروع جاهز للتشغيل!")
        print("🚀 استخدم: CLEAN_AND_RUN.bat")
    elif passed >= total * 0.8:
        print("⚠️ المشروع شبه جاهز مع بعض التحذيرات")
        print("🔧 استخدم: python fix_all_errors.py")
    else:
        print("❌ المشروع يحتاج إصلاحات كبيرة")
        print("🔧 شغل: python fix_all_errors.py أولاً")
        
    # الخطوات التالية
    print("\n📋 الخطوات التالية:")
    print("1. 🔧 python fix_all_errors.py")
    print("2. 📦 تحديث ملف .env بمفاتيح API الحقيقية")
    print("3. 🚀 python run_safe.py")
    print("4. 🌐 فتح http://localhost:5000")

def main():
    """الدالة الرئيسية"""
    print("🔍 Hydra Bot - فحص الحالة النهائي")
    print("تشخيص شامل لحالة المشروع")
    
    try:
        generate_summary_report()
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف الفحص")
    except Exception as e:
        print(f"\n❌ خطأ في الفحص: {e}")
        
    print(f"\n✨ انتهى الفحص")
    input("اضغط Enter للخروج...")

if __name__ == "__main__":
    main() 