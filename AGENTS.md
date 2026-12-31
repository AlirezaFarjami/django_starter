# Django Starter

Read [CLAUDE.md](CLAUDE.md) for the shared project structure, commands, and coding conventions. The [English](README.en.md) and [Persian](README.md) guides walk through local login and adding a first feature.

When adding a domain app, register it in `config/settings/common.py`, include its versioned routes in `core/v1/urls.py`, and add its tests to `pytest.ini` discovery. Reuse the existing user model and authentication. The [auth reference](docs/auth-api-endpoints.md) describes the login flow.

Run `uv run python -m pytest` to test changes. For API changes, check the generated schema with `uv run python manage.py spectacular --validate --fail-on-warn`.
