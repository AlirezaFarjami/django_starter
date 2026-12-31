# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

**Django Starter** provides passwordless OTP auth (email/SMS), Google Sign-In, password login, and cookie-based JWT. Production uses Redis for OTP storage and sessions, and PostgreSQL for application data and the token blacklist. Models use UUIDv7 primary keys and API routes use URL-path versioning (`/api/v1/`). It ships auth, a staff panel and the infrastructure only — domain apps are added per project.

Python 3.14, Django 6.1, DRF 3.18. Dependencies are managed with **uv** (`pyproject.toml` + `uv.lock`); `requirements.txt` is a generated export, never hand-edit it.

## Commands

Use the `makefile` targets (all wrap `uv run`):

```bash
make dev              # Local setup, SQLite migrations and server. No .env required.
make run              # Dev server (config.settings.dev)
make migrate          # Apply migrations
make makemigrations   # Generate migrations
make pre-commit       # ruff format && ruff check --fix  — run before committing
make requirements     # Regenerate requirements.txt from uv.lock (after dep changes)
```

Other:

```bash
uv sync                          # Install deps (add --no-dev for prod)
uv run python -m pytest          # Run the test suite
uv run python -m pytest users/tests/test_otp.py -k email_login  # First login
uv run mypy .                    # Type check
```

`pytest.ini` sets `DJANGO_SETTINGS_MODULE = config.settings.dev` and collects under `core/`, `users/`, and `panel/`. Add new app directories to `testpaths`.

## Architecture

### Settings split (`config/settings/`)
- `common.py` — shared settings (incl. `SIMPLE_JWT`)
- `dev.py` — SQLite, in-memory cache, console email backend. **This is the default** (`manage.py`, `wsgi.py`, `asgi.py` all default to `config.settings.dev`).
- `prod.py` — Postgres + Redis, HTTPS/HSTS headers, fail-loud env validation. Set `DJANGO_SETTINGS_MODULE=config.settings.prod`.
- `config/constants.py` — **all** env-var loading lives here; read config from `constants`, not scattered `os.environ` calls. `PROJECT_NAME` (env-driven) names the admin, the OpenAPI schema and the email subjects.

### Apps
- `core/` — shared infrastructure: `mixins.py` (`UuidMixin`), `admin.py` (`jalali_column`), `middleware.py`, `services/` (`jalali`, `logger`, `validators`, `translator`), and `v1/` (health check + the top-level `/api/v1/` URLconf that includes the users routes).
- `users/` — all authentication. Models (`User`, `SecurityAlert`), `authentication.py` (`CookieJWTAuthentication`: header → cookie fallback), `types.py`, `exceptions/` (DRF `APIException` subclasses), `services/` (business logic), `v1/` (versioned API), `management/commands/`, `tests/`.
- `panel/` — staff-only, read-only monitoring panel at `/panel/` (Django templates + vendored Tabler RTL, admin session auth). Views delegate to `panel/selectors.py`; Persian wording lives in `panel/vocabulary.py`.

A new domain app mirrors `users/`: `models.py`, `services/`, `selectors.py`, `v1/`, `tests/` — then `INSTALLED_APPS`, `core/v1/urls.py`, and `pytest.ini`'s `testpaths`.

### Routing
`config/urls.py` → `api/v1/` includes `core.v1.urls` → which includes `users.v1.urls` under `auth/`. All auth endpoints live at `/api/v1/auth/...`. See [docs/auth-api-endpoints.md](docs/auth-api-endpoints.md).

### Service layer
Business logic lives in `*_service.py` classes under each app's `services/` directory, not in views or models. Views stay thin and delegate to services. Models use `UuidMixin` for UUIDv7 primary keys.

## Conventions

These are enforced project standards — follow them for all new code. Full detail in [docs/](docs/).

**Naming** ([docs/backend-naming-standards.md](docs/backend-naming-standards.md)):
- Models: **no suffix**, singular PascalCase (`User`, not `UserModel`).
- Everything else takes a suffix: `Serializer`, `ViewSet` (or `View` for non-ViewSet CBVs), `Service`, `Selector`, `Permission` (prefixed `Is`/`Has`/`Can`), `Schema`/`DTO`, `Storage`.
- Signal handlers end in `_handler`/`_receiver`. Apps are lowercase snake_case domain names.
- Never access `.objects` directly in views — go through a Selector or Service.
- Use `TextChoices` for enums; keep model methods lean.

**Docstrings/comments** ([docs/docstrings-and-comments.md](docs/docstrings-and-comments.md)):
- Clean, well-named code first; comment only to add context the code can't convey.
- Docstrings explain **what** and **why**, never restate **how**.
- Always docstring a class when inheriting from or overriding framework behavior (explain *why*).

**Tests** ([docs/automated-testing.md](docs/automated-testing.md)):
- Pattern: `test_<subject>__when_<context>__then_<expected_behavior>` (double-underscore separators).
- HTTP variant: `test_<verb>_<endpoint>__when_<context>__then_<behavior>`.
- Don't put status codes in names unless the status is the subject (rate-limit/auth tests).
- Uses `pytest` + `pytest-django` + `model-bakery`.

## Notes

- `db.sqlite3`, `general.log`, and `media/` are local dev artifacts.
- Docker: `docker compose up` brings up the app with Postgres + Redis; see `Dockerfile`, `docker-compose.yml`, `docker-entrypoint.sh`.
- Staff surfaces (`/admin/`, `/panel/`) render Jalali dates in Tehran time; the API stays Gregorian/UTC.
- Commit/push only when asked; run `make pre-commit` first.
