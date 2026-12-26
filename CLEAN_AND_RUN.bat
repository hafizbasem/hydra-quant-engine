@echo off
chcp 65001 > nul
title Hydra Bot - Clean & Run

echo.
echo ████████████████████████████████████████████████████
echo    🤖 Hydra Trading Bot - Clean & Run 🤖
echo ████████████████████████████████████████████████████
echo.

:: التحقق من Python
echo 🔍 فحص Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python غير مثبت أو غير موجود في PATH
    echo.
    echo 💡 تحميل Python من: https://python.org
    echo 📋 تأكد من تحديد "Add to PATH" أثناء التثبيت
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo ✅ Python %PYTHON_VERSION% موجود

:: الانتقال لمجلد المشروع
cd /d "%~dp0"
echo 📁 المجلد الحالي: %CD%

echo.
echo 🧹 تنظيف وإصلاح المشروع...
echo ----------------------------------------

:: تشغيل أداة الإصلاح
echo 🔧 تشغيل أداة الإصلاح الشاملة...
python fix_all_errors.py
if errorlevel 1 (
    echo ⚠️ حدثت بعض المشاكل أثناء الإصلاح
    echo 💡 سيتم المتابعة بالتشغيل...
)

echo.
echo 📦 تثبيت المتطلبات...
echo ----------------------------------------

:: تثبيت المتطلبات الأساسية
python -m pip install --upgrade pip >nul 2>&1
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo ⚠️ فشل في تثبيت بعض المتطلبات
    echo 🔄 محاولة تثبيت المتطلبات الأساسية...
    
    python -m pip install flask flask-socketio requests python-binance python-dotenv
    
    if errorlevel 1 (
        echo ❌ فشل في تثبيت المتطلبات الأساسية
        echo 💡 تحقق من اتصال الإنترنت
        pause
        exit /b 1
    )
)

echo ✅ تم تثبيت المتطلبات

echo.
echo 🚀 بدء تشغيل Hydra Bot...
echo ----------------------------------------

:: تشغيل البوت
echo 🌐 تحميل لوحة التحكم...
echo 📱 سيتم فتح http://localhost:5000 تلقائياً
echo.
echo ⏹️ اضغط Ctrl+C لإيقاف البوت
echo.

:: فتح المتصفح تلقائياً بعد 3 ثوان
start "" timeout /t 3 /nobreak && start http://localhost:5000

:: تشغيل البوت
python run_safe.py

echo.
echo ⏹️ تم إنهاء البوت
echo 💾 تم حفظ جميع البيانات
echo.
pause 