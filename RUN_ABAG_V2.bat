@echo off
chcp 65001 >nul
echo =====================================================================
echo    🚀 AL BLACK ARAKANIAN GUY (ABAG) V2 - ADVANCED LAUNCHER
echo    النظام المتطور لتحليل العملات الرقمية مع CoinMarketCap Pro API
echo =====================================================================
echo.

set PYTHON=python

echo [1/5] فحص Python...
if not exist "%PYTHON%" (
    echo ❌ خطأ: Python غير موجود في المسار المحدد
    echo 📥 يرجى تثبيت Python من: https://python.org
    pause
    exit /b 1
)

echo ✅ تم العثور على Python
%PYTHON% --version
echo.

echo [2/5] تثبيت وتحديث المكتبات المطلوبة...
%PYTHON% -m pip install --upgrade pip --quiet
%PYTHON% -m pip install flask requests pandas numpy --quiet --upgrade
echo ✅ تم تثبيت المكتبات

echo.
echo [3/5] إيقاف أي عمليات Python سابقة...
taskkill /F /IM python.exe 2>nul >nul

echo.
echo [4/5] التحقق من ملفات النظام...
if not exist "coinmarketcap_analyzer.py" (
    echo ❌ ملف CoinMarketCap Analyzer غير موجود
    pause
    exit /b 1
)

if not exist "grok_market_analyzer.py" (
    echo ❌ ملف Grok Analyzer غير موجود
    pause
    exit /b 1
)

echo ✅ جميع الملفات موجودة

echo.
echo [5/5] بدء تشغيل نظام ABAG V2...
echo.
echo =====================================================================
echo 🎯 مواصفات النظام المتطور:
echo.
echo 📡 CoinMarketCap Pro API:
echo   ▪️ بيانات مباشرة لأكثر من 200 عملة رقمية
echo   ▪️ دقة عالية في الأسعار والتغيرات
echo   ▪️ معلومات القيمة السوقية والحجم الدقيقة
echo.
echo 🤖 ذكاء اصطناعي متطور:
echo   ▪️ Grok 4 للتحليل العميق والتوقعات
echo   ▪️ تحليل خطوة بخطوة قابل للتحكم
echo   ▪️ توقعات زمنية دقيقة (1-3 ساعات)
echo.
echo 📊 لوحة تحكم احترافية:
echo   ▪️ جداول مباشرة لأعلى الصاعدة والهابطة
echo   ▪️ تحليل شامل لأفضل 3 فرص استثمارية
echo   ▪️ مراقبة حالة التحليل في الوقت الفعلي
echo   ▪️ واجهة عربية متطورة مع تأثيرات بصرية
echo.
echo 🌐 الداشبورد: http://localhost:5000
echo ⚡ CoinMarketCap Pro API مفعل: 54eae4fb-b861-413e-8c2e-924012ccbf7d
echo 🎛️ استخدم "ابدأ التحليل المتطور" لبدء التحليل
echo =====================================================================
echo.

echo فتح المتصفح تلقائياً...
timeout /t 3 /nobreak >nul
start http://localhost:5000

echo بدء تشغيل النظام المتطور...
echo.

%PYTHON% abag_dashboard_v2.py

echo.
echo =====================================================================
echo تم إيقاف نظام ABAG V2
echo شكراً لاستخدامك النظام المتطور!
echo =====================================================================
pause 