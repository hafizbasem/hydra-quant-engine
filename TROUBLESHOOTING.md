# 🔧 دليل حل المشاكل - Hydra Trading Bot

## 🚨 المشاكل الشائعة والحلول

### 1. خطأ في استيراد المكتبات (Import Errors)

#### المشكلة:
```
Import "dotenv" could not be resolved
Import "google.generativeai" could not be resolved
Import "binance" could not be resolved
```

#### الحل:
1. شغل `install_all.bat` لتثبيت جميع المكتبات
2. أو استخدم:
```bash
python -m pip install -r requirements.txt
```

### 2. خطأ في الاتصال بـ Binance

#### المشكلة:
```
❌ فشل في تهيئة Binance client
```

#### الحل:
1. تأكد من وجود ملف `.env` (شغل `setup.bat`)
2. تأكد من صحة مفاتيح API
3. تأكد من الاتصال بالإنترنت
4. للـ Testnet، تأكد من أن `USE_TESTNET=true`

### 3. خطأ في Gemini API

#### المشكلة:
```
❌ فشل في تهيئة Gemini client
```

#### الحل:
1. تأكد من وجود `GEMINI_API_KEY` في ملف `.env`
2. تأكد من صحة المفتاح من Google AI Studio

### 4. مشاكل Python

#### المشكلة:
```
Python is not installed or not in PATH
```

#### الحل:
1. تأكد من تثبيت Python 3.8 أو أحدث
2. أضف Python للـ PATH:
   - افتح PowerShell كمسؤول
   - شغل: `[Environment]::SetEnvironmentVariable("Path", $env:Path + ";$env:USERPROFILE\AppData\Local\Programs\Python\Python312", "Machine")`

### 5. مشاكل PowerShell

#### المشكلة:
```
The token '&&' is not a valid statement separator
```

#### الحل:
استخدم ملفات `.bat` بدلاً من أوامر PowerShell المباشرة

### 6. خطأ في إنشاء Grid Bot

#### المشكلة:
```
❌ فشل في إنشاء بوت للعملة
```

#### الحلول المحتملة:
1. تأكد من وجود رصيد كافي في الحساب
2. تأكد من أن العملة موجودة على Binance
3. تأكد من صحة حدود الشبكة (upper/lower limits)

## 🛠️ أدوات التشخيص

### 1. اختبار المكونات:
```bash
python test.py
```

### 2. فحص المكتبات:
```bash
python fix_imports.py
```

### 3. عرض السجلات:
- افتح مجلد `logs/`
- راجع `errors.log` للأخطاء

## 📞 الحصول على المساعدة

1. راجع `README.md` للتعليمات الكاملة
2. تأكد من تشغيل `setup.bat` أولاً
3. جرب `install_all.bat` لحل مشاكل المكتبات

## 🔄 إعادة تعيين البوت

إذا واجهت مشاكل مستمرة:
1. احذف ملف `.env`
2. احذف مجلد `data/`
3. شغل `setup.bat` من جديد
4. شغل `run.bat`

---
**ملاحظة**: معظم المشاكل تُحل بتشغيل `install_all.bat` ثم `setup.bat` 