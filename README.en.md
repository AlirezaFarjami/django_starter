# Django Starter

[راهنمای فارسی](README.md) · [Quick start](#quick-start) · [First feature](#build-your-first-feature) · [Prompts](prompts/README.md)

<a id="software-engineering-consulting"></a>
<img src="docs/images/alireza-farjami.png" alt="Alireza Farjami" width="140" align="right">

**I hope this starter gives you a solid foundation for the cool things you build!**

I’m **Alireza Farjami**, a software engineer and co-founder of [Berim.ai](https://berim.ai/), a platform that uses AI to help people book villas and other accommodations. I have over 4 years of experience building and maintaining software in production.

For software engineering and development consulting, message me on Instagram at [AlirezaBuilds](https://www.instagram.com/alirezabuilds/) or on Telegram at [@Alireza_Farjamii](https://t.me/Alireza_Farjamii).

Each **50-minute online session** costs **US$7**, converted at the day’s exchange rate.

---

Start a Django REST Framework backend with email or SMS login, Google Sign-In, cookie-based JWT, and a Persian staff panel. The project includes Django templates for staff and email. You supply the product UI and domain apps.

## Quick Start

From the repository root, run this with [uv](https://docs.astral.sh/uv/) and Make installed.

```bash
make dev
```

This installs the locked dependencies for Python 3.14, applies SQLite migrations, and starts Django. Local development uses an in-memory cache and prints email to the terminal. You can leave `.env` out and start without Docker, Redis, or provider accounts.

Open [the health check](http://127.0.0.1:8000/api/v1/health/) and look for `"status": "healthy"`. The root URL `/` has no view.

<details>
<summary>Run with uv alone</summary>

```bash
uv run --locked python manage.py migrate --noinput --settings=config.settings.dev
uv run --locked python manage.py runserver --settings=config.settings.dev
```

</details>

### Try your first login

Open [Swagger UI](http://127.0.0.1:8000/api/docs/) and use **Try it out** → **Execute** for each request in the same browser.

1. Send `POST /api/v1/auth/otp/send/` with `{"identifier":"demo@example.com"}`.
2. In the server terminal, find the six-digit code on its own line in the email. Within two minutes, send `POST /api/v1/auth/otp/verify/` with `{"identifier":"demo@example.com","otp":"123456"}`. Replace `123456` with your code, keeping the quotes.
3. Run `GET /api/v1/auth/me/`. You should see `demo@example.com`. The first login creates the user and the browser sends the login cookies automatically.

For staff access, run `uv run python manage.py createsuperuser` in a second terminal. Sign in at [Django admin](http://127.0.0.1:8000/admin/) and open [the staff panel](http://127.0.0.1:8000/panel/).

## Build your first feature

To rename the project, copy [`.env.example`](.env.example) to `.env` if needed, set `PROJECT_NAME`, and restart the server. This sets the admin header, API title, and email subjects.

### A page with Django templates

Create `templates/home.html` with `<h1>My first page</h1>`. In [config/urls.py](config/urls.py), import `TemplateView` alongside the other imports and append a route after the existing `urlpatterns` list. Open [the root URL](http://127.0.0.1:8000/) to see the page.

```python
from django.views.generic import TemplateView

urlpatterns.append(
    path("", TemplateView.as_view(template_name="home.html"), name="home")
)
```

### A new API resource

1. Create a domain app with `uv run python manage.py startapp notes`. Add `notes` to `INSTALLED_APPS` in [common.py](config/settings/common.py) and to `testpaths` in [pytest.ini](pytest.ini).
2. Put the app's routes in `notes/v1/urls.py` and include them in [core/v1/urls.py](core/v1/urls.py) under `notes/`. Follow the [project conventions](CLAUDE.md) for models, services, selectors, and tests.
3. After adding models, run `make makemigrations`, `make migrate`, and `uv run python -m pytest`.

Try the example below in a fresh checkout. For [small changes](prompts/development/small-feature.md), use one chat. For larger features, choose [quick](prompts/development/large-feature.md#quick) or [step by step](prompts/development/large-feature.md#step-by-step).

> Read CLAUDE.md and inspect the existing v1 routes. Create a notes app with GET and POST at /api/v1/notes/. Each note has a title, body, and owner. Require login, set the owner from the request, and only return the current user's notes. Reuse the existing authentication. Register the app, routes, and test directory. Generate the migration and run tests covering anonymous requests, creation, and isolation between two users.

## Environment Variables

See [`.env.example`](.env.example) for the full list. SMS is off by default. Set `SMS_BACKEND` to the import path of [your SMS delivery function](docs/sms.md). Google Sign-In needs `GOOGLE_CLIENT_ID`. Development email always goes to the console. Configure SMTP for production email.

## Features

- **Django REST Framework** with URL-path API versioning (`/api/v1/`)
- **OTP authentication** — passwordless login via email or SMS (auto-creates users)
- **Google Sign-In** — verify Google ID token, link or create user
- **Password login** — identifier (email/phone) + password
- **Cookie-based JWT** — HTTP-only `access_token` + `refresh_token` cookies; header fallback for API clients
- **OTP-gated password change** — request/verify/complete flow with short-lived temp token cookie
- **Custom User model** — UUIDv7 PK, optional username (auto-generated), `email`, `phone`, `google_id`
- **Token blacklist** — refresh token rotation with blacklisting on every use
- **Lockout + security alerts** — identifier-keyed brute-force lockout, each lockout stored for staff to read
- **CORS** configured for frontend integration
- **Rate throttling** — per-scope DRF throttles plus a global daily OTP cap
- **Redis cache** — stores OTPs, sessions, and throttle counters in production. The JWT blacklist uses the database.
- **Staff panel** — read-only Tabler dashboard at `/panel/` over accounts and lockouts
- **Docker** — Postgres + Redis compose setup
- **Type checking** — mypy + pyright
- **Code quality** — ruff
- **Tests** — pytest suite covering auth, panel, and core

## Commands

```bash
make dev              # Apply local migrations and start the dev server
make run              # Start dev server
make migrate          # Apply migrations
make makemigrations   # Generate new migrations
make pre-commit       # Format & lint (ruff)
make requirements     # Regenerate requirements.txt from uv.lock
uv run python -m pytest  # Run the test suite
```

## Project Structure

```
config/              # Django settings (common / dev / prod split)
  settings/
    common.py        # Shared settings
    dev.py           # SQLite + in-memory cache + console email
    prod.py          # Postgres + Redis + HTTPS/HSTS headers + fail-loud validation
  constants.py       # All env-var loading in one place
core/                # Shared utilities
  mixins.py          # UuidMixin (UUIDv7 PK for models)
  admin.py           # jalali_column — Jalali stand-in for admin datetime columns
  middleware.py      # OperatorTimezoneMiddleware (Tehran on /admin/ and /panel/)
  services/
    jalali.py        # Gregorian → Jalali formatting
    logger.py        # Logger wrapper
    validators.py    # Phone number validator
users/               # User app — all authentication logic
  models.py          # User + SecurityAlert models
  authentication.py  # CookieJWTAuthentication (header → cookie fallback)
  types.py           # AuthenticatedUser protocol for type hints
  exceptions/        # DRF APIExceptions (OTP, JWT, identifier, SMS, security)
  services/
    otp_service.py   # Generate, store, verify OTPs (Django cache)
    otp_sender.py    # OTPSender → EmailSender / SMSSender
    identifier_service.py  # Identifier routing (email vs +98 phone)
    jwt_service.py   # Cookie helpers + password-change temp tokens
    google_auth_service.py # Google ID token verification
    email_service.py # HTML email via Django mail
    sms_service.py   # OTP and notification delivery via SMS_BACKEND
    security_service.py    # Brute-force lockout + SecurityAlert rows
    notifier.py      # Post-identifier-change notifications
    throttle_service.py    # OTPGlobalDailyThrottle
  v1/
    urls.py          # All /api/v1/auth/ routes
    serializers.py
    permissions.py   # HasPasswordChangeToken
    views/
      otp_views.py             # SendOTPView, VerifyOTPView
      auth_views.py            # PasswordLoginView, LogoutView, TokenRefreshView
      google_login_view.py     # GoogleLoginView
      password_change_views.py # OTP-gated password change flow
      djoser_views.py          # /me, /upsert-identifier
  templates/email/   # HTML email templates (OTP, identifier-changed)
  tests/             # pytest suite
panel/               # Staff-only monitoring panel (Django templates)
```

## Monitoring Panel

Staff-only, read-only panel at `/panel/` (Django templates, admin session login): dashboard with account stats, user lookup, and the security-alert log. Editing stays in the Django admin.

UI is [Tabler](https://tabler.io) — the RTL build, vendored at `panel/static/panel/vendor/tabler.rtl.min.css` (no CDN; served by WhiteNoise in prod). To upgrade, re-download that one file from `@tabler/core@<version>/dist/css/tabler.rtl.min.css`. Brand assets (navbar logo, tab icon) belong in `static/brand/` — a project-level `STATICFILES_DIRS` entry, so the Django admin can use the icon too. The starter ships a placeholder `static/brand/icon.png`, already linked as the tab icon in `panel/templates/panel/base.html` and `templates/admin/base_site.html`: replace the file with the project's own, and swap the navbar brand text in `base.html` for a logo.

Panel labels are Persian; model `TextChoices` labels stay English for the API. The wording lives in `panel/vocabulary.py`, exposed to templates by the `panel_labels` filters.

### Dates on the staff surfaces

Both `/panel/` and `/admin/` show Jalali (Shamsi) dates in Tehran local time; storage and the API stay Gregorian/UTC. Conversion is `core.services.jalali` — used by the panel's `{{ value|jalali }}` filter and by `core.admin.jalali_column`, which stands in for admin datetime columns (Django's admin renders `DateTimeField` Gregorian-only, with no formatting hook). `core.middleware.OperatorTimezoneMiddleware` additionally activates Asia/Tehran on those two paths so admin date filters and the "Now" shortcut land on the right day.

## API Documentation

Interactive docs are generated from the code (drf-spectacular):

| URL | What |
|---|---|
| `/api/docs/` | Swagger UI — browse + "Try it out" (uses your login cookie) |
| `/api/redoc/` | ReDoc — read-only reference |
| `/api/schema/` | Raw OpenAPI 3 schema — Postman/Insomnia import, client codegen |

## API Endpoints

All auth endpoints live under `/api/v1/auth/`. See [docs/auth-api-endpoints.md](docs/auth-api-endpoints.md) for full request/response documentation.

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `otp/send/` | POST | — | Send OTP to email or phone |
| `otp/verify/` | POST | — | Verify OTP → login (auto-creates user if new) |
| `login/` | POST | — | Password login |
| `google/` | POST | — | Google Sign-In |
| `logout/` | POST | — | Clear all auth cookies |
| `refresh/` | POST | — | Rotate access/refresh tokens |
| `me/` | GET, PATCH | ✓ | Read the current profile or change the username |
| `password-change/request-otp/` | POST | ✓ | Request OTP for password change |
| `password-change/verify-otp/` | POST | ✓ | Verify OTP, set temp token cookie |
| `password-change/complete/` | POST | ✓ + temp token | Set new password |
| `password-change/with-old-password/` | POST | ✓ | Change password with old password |
| `upsert-identifier/` | POST | ✓ | Add or change email/phone (OTP-verified) |

## Production Setup

Set independent random values for `DJANGO_SECRET_KEY` and `JWT_SECRET_KEY`, configure `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`, and fill in credentials for the providers you use. See the [deployment guides](docs/infrastructure/README.md).

For Docker Compose, create `.env` from [`.env.example`](.env.example) and set `POSTGRES_PASSWORD` and `REDIS_PASSWORD` alongside the settings above. Compose supplies the connection URLs and runs migrations and static file collection on startup.

```bash
docker compose up
```

For a deployment outside Compose, set `DATABASE_URL` (PostgreSQL) and `REDIS_URL`. Set `DJANGO_SETTINGS_MODULE=config.settings.prod` in the process environment for both management commands and the application server.

```bash
mkdir -p logs
uv sync --locked --no-dev
uv run --no-dev python manage.py migrate
uv run --no-dev python manage.py collectstatic --noinput
```
