# شروع کار با Django Starter

[English README](README.md) · [اجرای محلی](#اجرای-محلی) · [اولین قابلیت محصول](#اولین-قابلیت-محصول)

<div dir="rtl">

<a id="consulting"></a>
<img src="docs/images/alireza-farjami.png" alt="علیرضا فرجامی" width="140" align="left">

**امیدوارم این پروژه زیربنای کارهای باحالتون باشه!**

من **علیرضا فرجامی** هستم و بیش از ۴ سال تجربهٔ توسعه و نگهداری نرم‌افزار در محیط پروداکشن دارم.

برای مشاوره در زمینهٔ مهندسی و توسعهٔ نرم‌افزار، می‌تونین توی اینستاگرام به <a href="https://www.instagram.com/alirezabuilds/" dir="ltr">AlirezaBuilds</a> یا توی تلگرام به <a href="https://t.me/Alireza_Farjamii" dir="ltr">@Alireza_Farjamii</a> پیام بدین.

جلسه‌ها **آنلاین و ۵۰ دقیقه‌ای** هستن. هزینهٔ هر جلسه **۷ دلار به نرخ روز** محاسبه می‌شه.

</div>

---

اگر می‌خواهید یک بک‌اند جنگو بسازید، می‌توانید از اولین قابلیت محصولتان شروع کنید. این پروژه ورود با کد یک‌بارمصرف، رمز عبور و گوگل، مدیریت نشست با کوکی و پنل فارسی کارکنان را آماده دارد. قالب‌های جنگو برای پنل، ادمین و ایمیل هستند. رابط کاربری محصول را خودتان اضافه می‌کنید.

## اجرای محلی

بعد از نصب [uv](https://docs.astral.sh/uv/) و Make، در پوشه‌ای که `manage.py` قرار دارد این دستور را اجرا کنید.

```bash
make dev
```

این دستور وابستگی‌ها را با پایتون ۳٫۱۴ نصب می‌کند، جدول‌های SQLite را می‌سازد و سرور را بالا می‌آورد. برای اولین اجرا به فایل `.env`، داکر، ردیس یا حساب سرویس پیامک و ایمیل نیازی ندارید.

اگر Make ندارید، همین دو دستور را به‌ترتیب اجرا کنید.

```bash
uv run --locked python manage.py migrate --noinput --settings=config.settings.dev
uv run --locked python manage.py runserver --settings=config.settings.dev
```

[صفحهٔ بررسی سلامت](http://127.0.0.1:8000/api/v1/health/) را باز کنید. اگر مقدار `status` برابر `healthy` است، سرور آماده است. مسیر اصلی `/` فعلاً صفحه‌ای ندارد و خطای ۴۰۴ در آن طبیعی است.

## اولین ورود با ایمیل

در [Swagger](http://127.0.0.1:8000/api/docs/) هر درخواست را باز کنید، **Try it out** را بزنید و با **Execute** اجرا کنید. هر سه مرحله را در همان مرورگر انجام دهید.

۱. برای درخواست کد، به `POST /api/v1/auth/otp/send/` این داده را بدهید.

```json
{"identifier": "demo@example.com"}
```

۲. در ترمینالی که سرور را اجرا کرده‌اید، متن ایمیل را پیدا کنید. کد شش‌رقمی در یک خط جداست و دو دقیقه اعتبار دارد. در درخواست `POST /api/v1/auth/otp/verify/` کد خودتان را جای `123456` بگذارید و گیومه‌ها را نگه دارید.

```json
{"identifier": "demo@example.com", "otp": "123456"}
```

۳. درخواست `GET /api/v1/auth/me/` را اجرا کنید. اگر ایمیل `demo@example.com` را می‌بینید، حساب ساخته شده و مرورگر کوکی ورود را فرستاده است.

برای دیدن پنل، در ترمینال دیگری با دستور `uv run python manage.py createsuperuser` حساب مدیر بسازید. وارد [ادمین جنگو](http://127.0.0.1:8000/admin/) شوید و [پنل فارسی](http://127.0.0.1:8000/panel/) را باز کنید.

## اولین قابلیت محصول

برای تغییر نام در پنل ادمین، مستندات API و عنوان ایمیل‌ها، اگر `.env` ندارید یک کپی از [`.env.example`](.env.example) با نام `.env` بسازید. مقدار `PROJECT_NAME` را تغییر دهید و سرور را دوباره اجرا کنید.

### ساخت یک صفحه با قالب جنگو

فایل `templates/home.html` را بسازید و داخلش `<h1>سلام دنیا</h1>` بنویسید. در [config/urls.py](config/urls.py) خط اول را کنار بقیهٔ importها و دستور دوم را بعد از تعریف `urlpatterns` بگذارید.

```python
from django.views.generic import TemplateView

urlpatterns.append(
    path("", TemplateView.as_view(template_name="home.html"), name="home")
)
```

حالا [صفحهٔ اصلی](http://127.0.0.1:8000/) را باز کنید. باید «سلام دنیا» را ببینید.

### ساخت API با دستیار کدنویسی

این متن را در ریشهٔ پروژه به دستیار بدهید. می‌توانید به‌جای یادداشت، قابلیت موردنظر خودتان را توضیح دهید.

> ابتدا [CLAUDE.md](CLAUDE.md) و مسیرهای نسخهٔ اول API را بخوان. یک اپ به نام `notes` بساز که کاربر واردشده بتواند با `POST /api/v1/notes/` یادداشت بسازد و با `GET /api/v1/notes/` فقط یادداشت‌های خودش را ببیند. هر یادداشت عنوان، متن و مالک دارد. مالک را از `request.user` بگیر و از احراز هویت موجود استفاده کن. اپ، مسیرها و پوشهٔ تست را ثبت کن و مایگریشن بساز. برای درخواست مهمان، ساخت یادداشت و جدا بودن یادداشت‌های دو کاربر تست بنویس و اجرا کن.

### ساخت API به‌صورت دستی

۱. دستور `uv run python manage.py startapp notes` را اجرا کنید. نام `notes` را به `INSTALLED_APPS` در [تنظیمات مشترک](config/settings/common.py) و به `testpaths` در [pytest.ini](pytest.ini) اضافه کنید.

۲. مدل را در `notes/models.py` تعریف کنید. مسیرهای اپ را در `notes/v1/urls.py` بنویسید و با `path("notes/", include("notes.v1.urls"))` به [مسیرهای نسخهٔ اول](core/v1/urls.py) اضافه کنید.

۳. بعد از نوشتن مدل و تست‌ها، دستورهای زیر را اجرا کنید.

```bash
uv run python manage.py makemigrations notes
uv run python manage.py migrate
uv run python -m pytest
```

پیش از انتشار، [تنظیمات محیط عملیاتی](README.md#production-setup) را بخوانید. ورود پیامکی به تنظیمات SMS.ir و ورود با گوگل به `GOOGLE_CLIENT_ID` نیاز دارد.
