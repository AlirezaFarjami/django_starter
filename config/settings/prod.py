# ruff: noqa: F403, F405

from .common import *
from os import getenv

from django.core.exceptions import ImproperlyConfigured

from config.constants import (
    DJANGO_SECRET_KEY,
    JWT_SECRET_KEY,
    REDIS_URL,
    DATABASE_URL,
    MAIL_HOST,
    MAIL_PORT,
    MAIL_USER,
    MAIL_PASSWORD,
    MAIL_FROM_ADDRESS,
    MAIL_FROM_NAME,
)

import dj_database_url


DEBUG = False

# Fail loudly rather than booting prod with an insecure fallback secret key.
if not DJANGO_SECRET_KEY:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY must be set in production.")
SECRET_KEY = DJANGO_SECRET_KEY

if not DATABASE_URL:
    raise ImproperlyConfigured("DATABASE_URL must be set in production.")

if JWT_SECRET_KEY.startswith("django-insecure"):
    raise ImproperlyConfigured("JWT_SECRET_KEY must be set in production.")


# Security headers / cookies. Assumes TLS is terminated in front of the app.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = getenv("SECURE_SSL_REDIRECT", "True") == "True"
# Secure-only cookies break logins/CSRF on plain-HTTP deployments (no TLS yet);
# override to False alongside SECURE_SSL_REDIRECT until TLS is terminated upstream.
SESSION_COOKIE_SECURE = getenv("SESSION_COOKIE_SECURE", "True") == "True"
CSRF_COOKIE_SECURE = getenv("CSRF_COOKIE_SECURE", "True") == "True"
SECURE_HSTS_SECONDS = 60 * 60 * 24 * 365  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

# Serve static files (admin, DRF browsable API) from the app process via
# WhiteNoise — no separate web server needed for statics.
MIDDLEWARE.insert(
    MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1,
    "whitenoise.middleware.WhiteNoiseMiddleware",
)
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
    },
}

# SIMPLE_JWT is defined in common.py and shared across environments.

# Console for `docker logs`, plus a small rotating file on the logs volume:
# grep-able history that survives container replacement, capped at ~10MB
# total (5MB active + 1 backup), without external log infrastructure.
LOGGING["handlers"]["file"] = {
    "class": "logging.handlers.RotatingFileHandler",
    "filename": BASE_DIR / "logs" / "general.log",
    "maxBytes": 5 * 1024 * 1024,
    "backupCount": 1,
    "formatter": "verbose",
}

# Cache configuration
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": REDIS_URL,
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    }
}
# Use Redis for session storage instead of database
SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases
DATABASES = {
    "default": dj_database_url.config(
        default=DATABASE_URL,
        conn_max_age=600,
    )
}


MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {
            "host": MAIL_HOST,
            "port": MAIL_PORT,
            "username": MAIL_USER,
            "password": MAIL_PASSWORD,
            "use_tls": False,
            "use_ssl": True,
        },
    },
}
DEFAULT_FROM_EMAIL = f"{MAIL_FROM_NAME} <{MAIL_FROM_ADDRESS}>"
