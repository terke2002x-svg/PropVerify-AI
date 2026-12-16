# نظام التحقق العقاري الذكي – نسخة Gemini

## التشغيل على Windows

افتح PowerShell داخل مجلد المشروع، ثم نفّذ:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

افتح الرابط الذي يظهر في PowerShell، غالباً:
http://localhost:8501

## استخدام Gemini
- أنشئ مفتاح Gemini API من Google AI Studio.
- أدخل المفتاح في الشريط الجانبي داخل التطبيق.
- ارفع الصك والمخطط، ثم اضغط استخراج البيانات.
- راجع النتائج يدوياً قبل المقارنة.

## ملاحظات
- ملفات PDF الممسوحة ضوئياً كصور قد لا يتم استخراج النص منها بهذه النسخة.
- المقارنة نصية وليست تحققاً هندسياً أو قانونياً نهائياً.
- لا تستخدم مستندات سرية أو حقيقية دون موافقة الجهة المختصة.
