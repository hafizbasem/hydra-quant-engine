@echo off
chcp 65001 >nul
echo ==============================================================================
echo    💎 AL BLACK ARAKANIAN GUY (ABAG) - PROFESSIONAL EDITION
echo    النظام الاحترافي لتحليل العملات الرقمية
echo ==============================================================================
echo.

set PYTHON=python

echo [1/4] فحص Python والمتطلبات...
if not exist "%PYTHON%" (
    echo ❌ Python غير موجود
    pause
    exit /b 1
)

echo ✅ Python موجود
%PYTHON% --version

echo.
echo [2/4] تثبيت المكتبات...
%PYTHON% -m pip install flask requests --quiet --upgrade

echo.
echo [3/4] إيقاف العمليات السابقة...
taskkill /F /IM python.exe 2>nul >nul

echo.
echo [4/4] بدء النظام الاحترافي...
echo.
echo ==============================================================================
echo 💎 النظام الاحترافي الجديد:
echo.
echo 🎨 التصميم:
echo   ▪️ ألوان احترافية: أبيض، أسود، أزرق
echo   ▪️ واجهة نظيفة وأنيقة
echo   ▪️ تجربة مستخدم متطورة
echo.
echo 📊 الأسعار المباشرة:
echo   ▪️ تحديث تلقائي كل 30 ثانية
echo   ▪️ أعلى 10 عملات صعوداً/هبوطاً
echo   ▪️ بيانات آخر ساعة و 24 ساعة
echo   ▪️ أسعار دقيقة من CoinMarketCap Pro
echo.
echo 🤖 التحليل الذكي:
echo   ▪️ تحليل شامل عند الطلب فقط
echo   ▪️ Grok 4 للتوقعات المتقدمة
echo   ▪️ أفضل 3 فرص استثمارية
echo   ▪️ توقعات زمنية دقيقة (1-3 ساعات)
echo.
echo 🎛️ التحكم الكامل:
echo   ▪️ بدء/إيقاف التحليل يدوياً
echo   ▪️ اختيار عدد العملات للتحليل
echo   ▪️ مراقبة حالة التحليل مباشرة
echo.
echo 🌐 الرابط: http://localhost:5000
echo ⚡ CoinMarketCap Pro API: نشط
echo 🔑 API Key: 54eae4fb-b861-413e-8c2e-924012ccbf7d
echo ==============================================================================
echo.

echo فتح النظام الاحترافي...
timeout /t 2 /nobreak >nul
start http://localhost:5000

echo تشغيل الخادم...
echo.

%PYTHON% abag_professional.py

echo.
echo ==============================================================================
echo تم إغلاق النظام الاحترافي
echo شكراً لاستخدام ABAG Professional Edition!
echo ==============================================================================
pause 