# نظام نمطي - Behavioral Biometric Authentication System

نظام تحقق حيوي سلوكي ذكي يكشف النمط السلوكي للمستخدم من خلال سرعة الكتابة وتوقيت ضغط المفاتيح.

## 🎯 الميزات

- ✅ **التحقق السلوكي الحيوي** - جمع ميزات من سلوك الكتابة (السرعة، التوقيت، الضغط)
- ✅ **كشف محتال ذكي** - اكتشاف الفروقات في النمط السلوكي بدقة عالية
- ✅ **التحقق الاحتياطي** - طلب تحقق بالوجه أو الصوت عند اكتشاف اختلاف
- ✅ **واجهة مستخدم احترافية** - تصميم عصري مع رسائل popup واضحة
- ✅ **API RESTful** - سهل التكامل مع تطبيقات أخرى

## 🛠 التكنولوجيا

**Backend:**
- Python 3.13
- Flask
- Statistics & Math libraries

**Frontend:**
- HTML5
- CSS3 (Gradients, Animations, Responsive Design)
- Vanilla JavaScript

**الخوارزميات:**
- Feature Extraction من سلوك الكتابة
- Weighted Euclidean Distance لقياس الاختلاف
- Normalization لتوحيد النطاقات

## 📦 المتطلبات

```
Flask>=2.0
```

## ⚙️ التثبيت والتشغيل

### 1. استنساخ المشروع
```bash
git clone https://github.com/your-username/pattern-system.git
cd pattern-system
```

### 2. إنشاء virtual environment (اختياري لكن مُفضّل)
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. تثبيت المتطلبات
```bash
pip install -r requirements.txt
```

### 4. تشغيل الخادم
```bash
python app.py
```

### 5. فتح المتصفح
```
http://localhost:5000
```

## 📋 الملفات الرئيسية

| الملف | الوصف |
|------|--------|
| `pattern_system.py` | كلاس `PatternSystem` - المحرك الرئيسي للتحقق |
| `app.py` | تطبيق Flask مع API endpoints |
| `templates/index.html` | واجهة المستخدم |
| `static/app.js` | منطق JavaScript والاتصال بـ API |
| `demo.py` | سكريبت توضيحي |
| `profiles.json` | قاعدة بيانات المستخدمين (يتم إنشاؤها تلقائياً) |

## 🔄 طريقة العمل

### التسجيل
```
المستخدم يكتب نصاً → النظام يجمع ميزات السلوك → حفظ النمط
```

### تسجيل الدخول
```
المستخدم يدخل بيانات → النظام يجمع ميزات السلوك الجديدة 
→ مقارنة مع النمط المحفوظ → قبول أو رفض
```

### عند اكتشاف اختلاف (>45% فرق)
```
الرفض + طلب تحقق احتياطي (وجه/صوت)
```

## 📊 معايير التحقق

- **العتبة (Threshold):** 0.45 (45% فرق معياري للرفض)
- **الأوزان:**
  - سرعة الكتابة: 5.0 (أعلى)
  - فواصل المفاتيح: 5.0 (أعلى)
  - الانحراف المعياري: 3.0
  - الباقي: 0.5-1.0

## 🧪 الاختبار

تشغيل اختبارات سريعة:
```bash
python -c "
from app import app, sys
client = app.test_client()
# ... اختبر الـ endpoints
"
```

## 📝 الترخيص

MIT License

## 👨‍💻 المساهمة

هل تريد تحسين المشروع؟ لا تتردد في فتح pull request أو issue!

## 📧 التواصل

للأسئلة والاقتراحات، تواصل معنا عبر GitHub Issues.

---

**ملاحظة:** هذا مشروع تجريبي تعليمي. في الإنتاج، استخدم خدمات احترافية للتحقق البيومتري (Face/Voice Recognition APIs).

