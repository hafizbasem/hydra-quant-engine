@echo off
chcp 65001 >nul
echo ====================================================================
echo    🚀 AL BLACK ARAKANIAN GUY (ABAG) - LAUNCHER
echo    نظام تحليل العملات الرقمية المتطور
echo ====================================================================
echo.

set PYTHON=python

echo [1/4] تحقق من Python...
if not exist "%PYTHON%" (
    echo ❌ خطأ: Python غير مثبت في المسار المتوقع
    echo 📥 يرجى تثبيت Python من: https://python.org
    pause
    exit /b 1
)

echo ✅ تم العثور على Python
%PYTHON% --version
echo.

echo [2/4] تثبيت المتطلبات...
%PYTHON% -m pip install flask flask-cors aiohttp pandas numpy ta requests --quiet --upgrade

echo.
echo [3/4] إيقاف أي عمليات Python سابقة...
taskkill /F /IM python.exe 2>nul

echo.
echo [4/4] بدء تشغيل نظام ABAG...
echo.
echo ====================================================================
echo 🎯 مواصفات النظام:
echo ▪️ تحليل 50+ عملة رقمية من Binance
echo ▪️ ذكاء اصطناعي متطور بـ Grok 4
echo ▪️ توقعات دقيقة للساعات القادمة (1-3 ساعات)
echo ▪️ تحليل خطوة بخطوة قابل للتحكم
echo ▪️ بيانات مباشرة كل 30 ثانية
echo ▪️ واجهة عربية احترافية
echo.
echo 🌐 الداشبورد: http://localhost:5000
echo ⚡ البيانات المباشرة تعمل تلقائياً
echo 🎛️ استخدم "ابدأ التحليل" لتحليل مخصص
echo ====================================================================
echo.

echo فتح المتصفح...
timeout /t 3 /nobreak >nul
start http://localhost:5000

echo بدء تشغيل النظام...
echo.

%PYTHON% abag_dashboard.py

echo.
echo ====================================================================
echo تم إيقاف النظام
echo ====================================================================
pause 