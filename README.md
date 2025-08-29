
# نظام إدارة الطلبات — نسخة مُصحَّحة وبسيطة

هذه نسخة نظيفة وعملية مبنية من الصفر بناءً على ملفاتك الأصلية، مع إصلاح أهم المشكلات:

- إزالة الاستيرادات غير الصحيحة مثل `src.models.*` وتوحيد البنية.
- إزالة الأجزاء الناقصة (`...`) واستبدالها بكود مكتمل.
- إنشاء نماذج: `User`, `Sale`, `Expense` مع صلاحيات عرض للبيانات الحساسة.
- إضافة واجهات برمجية (Blueprints): مصادقة، مبيعات، مصاريف.
- واجهة أمامية بسيطة (HTML/JS/CSS) تعمل مباشرة.

## التشغيل محلياً
1. تثبيت المتطلبات:
   ```bash
   pip install flask flask_sqlalchemy flask_migrate flask_cors werkzeug
   ```
2. تشغيل التطبيق:
   ```bash
   python app.py
   ```
   سيتم إنشاء قاعدة بيانات SQLite باسم `orders.db` تلقائياً.

## إنشاء مستخدم مسؤول (Admin)
بعد أول تشغيل، افتح Python shell ونفّذ:
```python
from app import create_app, db
from models import User
app = create_app()
with app.app_context():
    u = User(username='admin', email='admin@example.com', role='admin')
    u.set_password('admin123')
    db.session.add(u); db.session.commit()
    print('Admin created: admin / admin123')
```

## المسارات الرئيسية (API)
- `POST /api/auth/login` — تسجيل دخول: `{ "username": "...", "password": "..." }`
- `POST /api/auth/logout`
- `GET /api/auth/me`
- `GET /api/sales/` — قائمة المبيعات (المشرف يرى السعر/التكلفة/الربح)
- `POST /api/sales/` — إضافة عملية بيع
- `PUT /api/sales/<id>` — تعديل عملية
- `DELETE /api/sales/<id>` — حذف (للمشرف فقط)
- `GET /api/expenses/` — قائمة المصاريف (للمشرف فقط)
- `POST /api/expenses/` — إضافة مصروف
- `GET /api/expenses/summary` — ملخص مصاريف

## الواجهات
- الصفحات: `static/index.html`, `static/admin.html`, `static/employee.html`
- شغّل السيرفر ثم افتح: http://localhost:5000/

---
> ملاحظة: احتفظنا بالسيناريو الأمني: الموظف لا يرى تكلفة الشراء، بينما المشرف يراها (مع الربح).
