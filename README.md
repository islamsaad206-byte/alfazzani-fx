# LIBYA FX RADAR

لوحة متابعة مالية وتحليلية خفيفة مبنية بـ FastAPI وSQLite لبيئة Termux على أندرويد.

## التشغيل
cd ~/libya-fx-radar
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000

## أهم المسارات
- GET / — لوحة المتابعة المدمجة
- GET /health — فحص حالة الخدمة
- GET /fx/latest — جلب وحفظ أسعار الصرف المرجعية
- POST /fx/parallel و GET /fx/parallel — حفظ واسترجاع قراءات السوق الموازي
- GET /commodities/energy — متابعة عناوين الطاقة والنفط
- GET /intelligence/pre-market-libya — توليد وحفظ موجز ما قبل السوق
- GET /intelligence/history — استرجاع سجل التقارير المحفوظة

## اختبار سريع
bash smoke_test.sh
