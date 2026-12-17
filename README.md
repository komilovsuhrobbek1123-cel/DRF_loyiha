# Klinika qabuli

Shifokor tanlash, bo'sh vaqtlarni ko'rish va qabulga yozilish tizimi.

**Jonli sayt:** https://drf-klinika-qabuli.onrender.com

| Sahifa | Manzil |
| --- | --- |
| Bosh sahifa (SSR) | https://drf-klinika-qabuli.onrender.com/ |
| Brauzerda yig'iladigan sahifa (CSR) | https://drf-klinika-qabuli.onrender.com/csr/ |
| Swagger hujjati | https://drf-klinika-qabuli.onrender.com/api/docs/ |
| Redoc hujjati | https://drf-klinika-qabuli.onrender.com/api/redoc/ |
| API | https://drf-klinika-qabuli.onrender.com/api/ |

> Sayt bepul hostingda turibdi. 15 daqiqa hech kim kirmasa uxlaydi, keyingi birinchi ochilish 1 daqiqagacha cho'ziladi. Uxlab turgach, saytda kiritilgan yangi ma'lumotlar o'chib, namunaviy holat tiklanadi.

## Texnologiyalar

Python 3.13, Django 5.2, Django REST Framework, SimpleJWT, django-filter, drf-spectacular, SQLite (PostgreSQL ham mumkin).

## Kompyuterda ishga tushirish (Windows)

Python 3.12 yoki undan yangisi o'rnatilgan bo'lishi kerak. Loyiha papkasida terminal oching:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

So'ng brauzerda http://127.0.0.1:8000/ manzilini oching.

Testlarni ishga tushirish:

```
python manage.py test
```

## Namunaviy foydalanuvchilar

`seed` buyrug'i quyidagilarni yaratadi. Hammasining paroli: `Demo#2026`

| Foydalanuvchi | Rol |
| --- | --- |
| `shifokor` | Shifokor |
| `bemor` | Bemor |

## Ma'lumotlar bazasi

- Specialty: mutaxassislik (name)
- Doctor: shifokor (user, full_name, specialty, room, experience, price, photo)
- Appointment: qabul (doctor, patient, date, time, complaint, file, status)

## Loyiha qoidalari

- Qabul vaqti 09:00 dan 17:00 gacha, har 30 daqiqada, tushlik 13:00-14:00.
- O'tib ketgan vaqtga va yakshanbaga yozilib bo'lmaydi.
- Bir vaqtga bitta shifokorga faqat bitta bemor yoziladi.
- Bemor bir vaqtning o'zida ikki shifokorga yozila olmaydi.
- Bekor qilingan vaqt yana bo'sh bo'ladi.
- Qabulni faqat bemorning o'zi va o'sha shifokor ko'radi.

## API manzillari

| Metod | Manzil | Vazifasi | Kimga ruxsat |
| --- | --- | --- | --- |
| GET | /api/doctors/ | Shifokorlar ro'yxati (filtr, qidiruv, tartiblash) | Hamma |
| GET | /api/doctors/{id}/free-slots/?date=2027-01-15 | Shu kundagi bo'sh vaqtlar | Hamma |
| POST | /api/doctors/ | Shifokor qo'shish (rasm bilan) | Admin |
| POST | /api/appointments/ | Qabulga yozilish (tahlil fayli bilan) | Kirgan foydalanuvchi |
| GET | /api/appointments/ | Mening qabullarim | Bemor, shifokor |
| POST | /api/appointments/{id}/confirm/ | Qabulni tasdiqlash | Shifokor |
| POST | /api/appointments/{id}/finish/ | Qabulni yakunlash | Shifokor |
| POST | /api/appointments/{id}/cancel/ | Qabulni bekor qilish | Bemor, shifokor |
| GET | /api/appointments/{id}/file/ | Tahlil faylini yuklab olish | Bemor, shifokor |

Hisob bilan ishlash:

| Metod | Manzil | Vazifasi |
| --- | --- | --- |
| POST | /api/auth/register/ | Ro'yxatdan o'tish |
| POST | /api/auth/login/ | Kirish, JWT olish (access, refresh) |
| POST | /api/auth/refresh/ | Access tokenni yangilash |
| POST | /api/auth/logout/ | Chiqish, refresh tokenni bekor qilish |
| POST | /api/auth/token/ | Oddiy Token olish |
| GET, PATCH | /api/auth/me/ | Mening profilim |
| POST | /api/auth/change-password/ | Parolni almashtirish |

Filtr, qidiruv va tartiblash namunalari: `?specialty=1, ?price_max=150000, ?experience_min=5, ?search=karimov, ?ordering=price`

Sahifalash: `?page=2&page_size=20`

### Swagger'da sinab ko'rish

1. `/api/docs/` sahifasini oching.
2. `POST /api/auth/login/` ga namunaviy foydalanuvchi nomi va parolini yuboring.
3. Javobdagi `access` qiymatidan nusxa oling.
4. Yuqoridagi **Authorize** tugmasini bosib, `jwtAuth` maydoniga qo'ying.
5. Endi himoyalangan manzillarni ham sinash mumkin.

## Qaysi mavzu qayerda ishlatilgan

| Mavzu | Fayl |
| --- | --- |
| SSR va CSR | `config/pages.py`, `templates/ssr.html`, `static/js/csr.js` |
| Ma'lumotlar bazasini loyihalash, sozlamalar | `clinic/models.py`, `config/settings.py` |
| Model, View, Serializer, Router | `clinic/models.py`, `views.py`, `serializers.py`, `urls.py` |
| Session, Token, JWT | `users/views.py`, `users/urls.py`, `config/settings.py` |
| Ruxsatlar | `clinic/permissions.py` |
| Filtrlash, qidiruv, tartiblash | `clinic/filters.py`, `clinic/views.py` |
| Pagination va throttling | `config/pagination.py`, `config/settings.py` |
| Statik fayllar, yuklash va yuklab olish | `config/files.py`, `config/storage.py`, `static/` |
| Testlash va hujjatlashtirish | `clinic/tests.py`, `users/tests.py`, `/api/docs/` |
| API xavfsizligi | `config/settings.py`, `config/validators.py`, `config/storage.py` |
| Deploy | `build.sh`, `render.yaml`, `requirements.txt` |

## GitHub'ga yuklash

GitHub'da bo'sh repozitoriy oching, keyin loyiha papkasida:

```
git init
git add .
git commit -m "Birinchi versiya"
git branch -M main
git remote add origin https://github.com/FOYDALANUVCHI/REPO.git
git push -u origin main
```

`.env` va `db.sqlite3` fayllari yuklanmaydi, ular `.gitignore` ichida yozilgan.

## Loyihani topshirish

O'qituvchiga ikkita havola yuboriladi:

1. GitHub repozitoriyingiz manzili.
2. Jonli sayt manzili: https://drf-klinika-qabuli.onrender.com

## Mustaqil ish

Loyihani o'zingizniki qilish uchun quyidagilardan kamida bittasini qo'shing:

- Shifokorning dam olish kunlarini (DayOff modeli) qo'shish va bo'sh vaqtlarda hisobga olish.
- Shifokor yozgan tashxis va retseptni bemorga ko'rsatish.
- Qabuldan keyin shifokorga baho berish imkonini qo'shish.

> Jonli saytda faqat boshlang'ich versiya turadi. O'zingiz qo'shgan o'zgarishlar u yerda ko'rinmaydi. O'z versiyangizni chiqarish uchun render.com saytida New > Blueprint bo'limidan repozitoriyingizni tanlang, `render.yaml` fayli tayyor.
