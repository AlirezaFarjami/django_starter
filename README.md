# Django Starter

[English README](README.en.md) · [اجرای لوکال](#اجرای-لوکال-روی-سیستم-خودتون) · [تست لاگین](#تست-لاگین-با-ایمیل) · [شخصی‌سازی پروژه](#پروژه-رو-از-کجا-تغییر-بدیم) · [پرامپت‌ها](prompts/README.md)

<div dir="rtl">

<a id="consulting"></a>
<img src="docs/images/alireza-farjami.png" alt="علیرضا فرجامی" width="140" align="left">

**امیدوارم این پروژه زیربنای کارهای باحالتون باشه!**

من **علیرضا فرجامی**، مهندس نرم‌افزار و هم‌بنیان‌گذار پلتفرم رزرو ویلا و اقامتگاه با هوش مصنوعی [بریم](https://berim.ai/)، هستم. بیش از ۴ سال تجربهٔ توسعه و نگهداری نرم‌افزار توی پروداکشن دارم.

برای مشاورهٔ مهندسی و توسعهٔ نرم‌افزار، از طریق اینستاگرام <a href="https://www.instagram.com/alirezabuilds/" dir="ltr">AlirezaBuilds</a> یا تلگرام <a href="https://t.me/Alireza_Farjamii" dir="ltr">@Alireza_Farjamii</a> پیام بدین.

جلسه‌ها آنلاین برگزار می‌شن و هر جلسهٔ **۵۰ دقیقه‌ای**، **۷ دلار به نرخ روز** هزینه داره.

</div>

---

لاگین با کد یک‌بارمصرف، پسورد و گوگل، کوکی‌های JWT و پنل فارسی از قبل آماده هستن. تمپلیت‌های جنگو برای پنل، ادمین و ایمیل‌هاست. فرانت‌اند محصول رو خودتون می‌سازین.

## اجرای لوکال روی سیستم خودتون

[uv](https://docs.astral.sh/uv/) و Make رو نصب کنین و کنار فایل `manage.py` این دستور رو بزنین.

```bash
make dev
```

این دستور پکیج‌ها رو با پایتون ۳٫۱۴ نصب می‌کنه، مایگریشن‌ها رو روی SQLite اجرا می‌کنه و سرور رو بالا میاره. برای شروع نیازی به `.env`، داکر، Redis یا سرویس ایمیل و پیامک ندارین.

بدون Make هم می‌تونین این دو دستور رو بزنین.

```bash
uv run --locked python manage.py migrate --noinput --settings=config.settings.dev
uv run --locked python manage.py runserver --settings=config.settings.dev
```

[لینک تست سرور](http://127.0.0.1:8000/api/v1/health/) رو باز کنین. اگه `"status": "healthy"` رو دیدین، سرور بالاست. مسیر `/` فعلاً صفحه‌ای نداره و ۴۰۴ می‌ده.

## تست لاگین با ایمیل

[Swagger](http://127.0.0.1:8000/api/docs/) رو باز کنین و توی همون تب بمونین. برای هر درخواست اول **Try it out** و بعد از وارد کردن اطلاعات، **Execute** رو بزنین.

۱. برای گرفتن کد، این JSON رو به `POST /api/v1/auth/otp/send/` بفرستین.

```json
{"identifier": "demo@example.com"}
```

۲. کد ۶ رقمی رو از ترمینال سرور بردارین. دو دقیقه وقت دارین کد رو جای `123456` بذارین و به `POST /api/v1/auth/otp/verify/` بفرستین.

```json
{"identifier": "demo@example.com", "otp": "123456"}
```

۳. `GET /api/v1/auth/me/` رو اجرا کنین. اگه `demo@example.com` رو دیدین، لاگین شدین.

توی یه ترمینال دیگه `uv run python manage.py createsuperuser` رو بزنین. با حساب جدید وارد [ادمین جنگو](http://127.0.0.1:8000/admin/) بشین و [پنل فارسی](http://127.0.0.1:8000/panel/) رو باز کنین.

## پروژه رو از کجا تغییر بدیم؟

اگه `.env` ندارین، از روی [`.env.example`](.env.example) بسازینش. برای تغییر اسم پروژه توی ادمین، Swagger و ایمیل‌ها، `PROJECT_NAME` رو عوض کنین و سرور رو ری‌استارت کنین.

### ساخت صفحهٔ اصلی با تمپلیت جنگو

فایل `templates/home.html` رو بسازین و توش `<h1>سلام دنیا</h1>` بنویسین. توی [config/urls.py](config/urls.py) خط اول رو کنار بقیهٔ importها و دستور دوم رو بعد از تعریف `urlpatterns` بذارین.

```python
from django.views.generic import TemplateView

urlpatterns.append(
    path("", TemplateView.as_view(template_name="home.html"), name="home")
)
```

حالا [صفحهٔ اصلی](http://127.0.0.1:8000/) رو باز کنین. باید «سلام دنیا» رو ببینین.

### ساخت API با هوش مصنوعی

برای شروع، پرامپت زیر رو به دستیار کدنویسی‌تون بدین. برای [تغییرهای کوچیک](prompts/development/small-feature.md) یه چت کافیه. برای فیچرهای بزرگ‌تر می‌تونین [سریع](prompts/development/large-feature.md#quick) یا [مرحله‌به‌مرحله](prompts/development/large-feature.md#step-by-step) جلو برین.

> [CLAUDE.md](CLAUDE.md) و مسیرهای API نسخهٔ اول رو بخون. با احراز هویت فعلی یه اپ `notes` بساز. فقط کاربر لاگین‌شده بتونه روی `/api/v1/notes/` با `POST` یادداشت بسازه و با `GET` یادداشت‌های خودش رو ببینه. عنوان و متن رو از ورودی بگیر و مالک رو از `request.user`. اپ، مسیرها و پوشهٔ تست رو ثبت کن و مایگریشن بساز. برای ساخت یادداشت، رد درخواست مهمان و دسترسی نداشتن به یادداشت‌های بقیه تست بنویس و اجرا کن.

### اگه خودتون API رو می‌نویسین

۱. با `uv run python manage.py startapp notes` اپ رو بسازین. `notes` رو به `INSTALLED_APPS` توی [common.py](config/settings/common.py) و `testpaths` توی [pytest.ini](pytest.ini) اضافه کنین.

۲. مدل رو توی `notes/models.py` و مسیرها رو توی `notes/v1/urls.py` تعریف کنین. بعد `path("notes/", include("notes.v1.urls"))` رو به `urlpatterns` توی [core/v1/urls.py](core/v1/urls.py) اضافه کنین.

۳. مایگریشن بسازین، مایگریت کنین و تست‌ها رو اجرا کنین.

```bash
uv run python manage.py makemigrations notes
uv run python manage.py migrate
uv run python -m pytest
```

قبل از دیپلوی، [تنظیمات پروداکشن](README.en.md#production-setup) رو چک کنین. برای لاگین با گوگل، `GOOGLE_CLIENT_ID` رو تنظیم کنین.

برای پیامک، مسیر تابع ارسال سرویس دلخواهتون رو توی `SMS_BACKEND` بذارین. اگه خالی باشه، ارسال پیامک غیرفعاله و می‌تونین با ایمیل وارد بشین. [راهنمای اتصال سرویس پیامک](docs/sms.md)
