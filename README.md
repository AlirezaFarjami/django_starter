# Django Starter

A production-ready Django REST Framework starter with OTP + Google authentication, cookie-based JWT, Redis, PostgreSQL, API versioning, and rate throttling. Clone it, rename it, and add your domain apps.

## Quick Start

```bash
# Install dependencies
uv sync

# Setup environment
cp .env.example .env  # Fill in the required values

# Run migrations
make migrate

# Start dev server
make run
```

## Environment Variables

All variables are documented in `.env.example`. The required ones to get started:

```env
DJANGO_SECRET_KEY=<long-random-value>
JWT_SECRET_KEY=<another-long-random-value>
```

`PROJECT_NAME` sets the admin header, the OpenAPI title and the email subjects — set it once per project.

For production, also set `DATABASE_URL`, `REDIS_URL`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, and the email/SMS/Google vars.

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
- **Redis cache** — used for OTP storage, sessions, and token blacklisting in production
- **Staff panel** — read-only Tabler dashboard at `/panel/` over accounts and lockouts
- **Docker** — Postgres + Redis compose setup
- **Type checking** — mypy + pyright
- **Code quality** — ruff
- **Tests** — pytest suite covering auth, panel, and core

## Commands

```bash
make run              # Start dev server
make migrate          # Apply migrations
make makemigrations   # Generate new migrations
make pre-commit       # Format & lint (ruff)
make requirements     # Regenerate requirements.txt from uv.lock
```

## Project Structure

```
config/              # Django settings (common / dev / prod split)
  settings/
    common.py        # Shared settings
    dev.py           # SQLite + console email + long-lived dev tokens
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
    otp_service.py   # Generate, store, verify OTPs (Redis cache)
    otp_sender.py    # OTPSender → EmailSender / SMSSender
    identifier_service.py  # Identifier routing (email vs +98 phone)
    jwt_service.py   # Cookie helpers + password-change temp tokens
    google_auth_service.py # Google ID token verification
    email_service.py # HTML email via Django mail
    sms_service.py   # SMS.ir OTP + notification messages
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

Add a domain app next to `users/` and follow the same layout: `models.py`, `services/`, `selectors.py`, `v1/`, `tests/`. Register its routes in `core/v1/urls.py`.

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
| `me/` | GET | ✓ | Current user profile |
| `password-change/request-otp/` | POST | ✓ | Request OTP for password change |
| `password-change/verify-otp/` | POST | ✓ | Verify OTP, set temp token cookie |
| `password-change/complete/` | POST | ✓ + temp token | Set new password |
| `password-change/with-old-password/` | POST | ✓ | Change password with old password |
| `upsert-identifier/` | POST | ✓ | Add or change email/phone (OTP-verified) |
| `health/` | GET | — | Health check |
| `admin/` | — | — | Django admin |

## Production Setup

1. Set all required env vars (see `.env.example`)
2. Point `DJANGO_SETTINGS_MODULE` to `config.settings.prod`
3. Set `DATABASE_URL` (Postgres) and `REDIS_URL`
4. Run `uv sync --no-dev && python manage.py migrate`

Or use Docker:

```bash
cp .env.example .env  # Fill in secrets
docker compose up
```
