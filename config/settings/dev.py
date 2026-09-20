# ruff: noqa: F403
from .common import *
from config.constants import BASE_DIR

DEBUG = True

# SIMPLE_JWT is defined in common.py and shared across environments.

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}
