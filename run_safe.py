#!/usr/bin/env python3
"""
Hydra Bot Safe Launcher
مُشغل آمن لبوت هايدرا
"""

import sys
import os
from pathlib import Path

def main():
    """تشغيل البوت بشكل آمن"""
    
    print("🤖 Hydra Trading Bot Launcher")
    print("=" * 40)
    
    # التحقق من Python
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ مطلوب")
        print(f"الإصدار الحالي: {sys.version}")
        input("اضغط Enter للخروج...")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # إضافة مجلد المشروع للمسار
    project_root = Path(__file__).parent.absolute()
    sys.path.insert(0, str(project_root))
    
    # التحقق من المتطلبات الأساسية
    required_modules = ['flask', 'requests']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} مفقود")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n⚠️ متطلبات مفقودة: {', '.join(missing_modules)}")
        print("💡 تشغيل: pip install flask requests flask-socketio python-binance")
        input("اضغط Enter للخروج...")
        return False
    
    # محاولة تشغيل البوت
    try:
        print("\n🚀 بدء تشغيل البوت...")
        
        # الخيار الأول: البوت مع لوحة التحكم
        try:
            print("🌐 تحميل لوحة التحكم...")
            from web_dashboard import app, socketio
            
            print("✅ لوحة التحكم جاهزة!")
            print("📱 افتح المتصفح على: http://localhost:5000")
            print("⏹️ اضغط Ctrl+C للإيقاف")
            
            socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
            
        except ImportError as e:
            print(f"⚠️ فشل تحميل لوحة التحكم: {e}")
            print("🔄 محاولة تشغيل البوت الأساسي...")
            
            # الخيار الثاني: البوت الأساسي
            from main import main as main_bot
            main_bot()
            
    except KeyboardInterrupt:
        print("\n⏹️ تم إيقاف البوت بواسطة المستخدم")
        
    except Exception as e:
        print(f"❌ خطأ في تشغيل البوت: {e}")
        print("💡 جرب تشغيل: python fix_all_errors.py")
        input("اضغط Enter للخروج...")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 