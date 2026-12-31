from os import getenv
from pathlib import Path

from dotenv import load_dotenv

# Base directory for the project
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

EMPTY_STRING, ZERO = "", 0


def _csv(name: str, default: str = EMPTY_STRING) -> list[str]:
    """Read a comma-separated env var into a stripped, non-empty list."""
    return [item.strip() for item in getenv(name, default).split(",") if item.strip()]


def _optional_int(name: str) -> int:
    """Treat blank values in .env.example like unset variables."""
    return int(getenv(name) or 0)


PROJECT_NAME = getenv("PROJECT_NAME", "Django Starter")

DJANGO_SECRET_KEY = getenv("DJANGO_SECRET_KEY", EMPTY_STRING)
# Separate HS256 secret for the short-lived password-change temp token (JWTService).
# Insecure dev fallback keeps first-run/tests working; prod.py requires a real value.
JWT_SECRET_KEY = getenv("JWT_SECRET_KEY") or "django-insecure-jwt-dev-only-change-me"

# Networking. Comma-separated env vars, with localhost-friendly defaults.
ALLOWED_HOSTS = _csv("ALLOWED_HOSTS", "localhost,127.0.0.1")
CORS_ALLOWED_ORIGINS = _csv(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
)

# Backing services. Both accept a single connection URL.
REDIS_URL = getenv("REDIS_URL") or None
USE_REDIS = REDIS_URL is not None
DATABASE_URL = getenv("DATABASE_URL") or None
USE_PSQL = DATABASE_URL is not None

# File Upload Settings
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10 MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # 10 MB

DJANGO_LOG_LEVEL = getenv("DJANGO_LOG_LEVEL", "INFO")

MAIL_HOST = getenv("MAIL_HOST", None)
MAIL_PORT = _optional_int("MAIL_PORT")
MAIL_USER = getenv("MAIL_USER", None)
MAIL_PASSWORD = getenv("MAIL_PASSWORD", None)
MAIL_FROM_NAME = getenv("MAIL_FROM_NAME", None)
MAIL_FROM_ADDRESS = getenv("MAIL_FROM_ADDRESS", None)
MAIL_FROM = (
    f"{MAIL_FROM_NAME} <{MAIL_FROM_ADDRESS}>"
    if MAIL_FROM_NAME and MAIL_FROM_ADDRESS
    else MAIL_FROM_ADDRESS
)


EMAIL_REGEX = r"^((?!\.)[\w\-_.]*[^.])(@\w+)(\.\w+(\.\w+)?[^.\W])$"
PHONE_REGEX = r"^\+98[0-9]{10}$"

# OTP / temp-token configuration
OTP_TTL_SECONDS = 120
OTP_CODE_LENGTH = 6
TEMP_TOKEN_TTL_SECONDS = 600
PASSWORD_RESET_TOKEN_COOKIE_NAME = "forgot_password_token"

# Brute-force lockout (SecurityService): wrong OTPs / passwords in a row before
# the identifier is locked, and how long the lock (and the counter) lasts.
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 10 * 60

# SMS.ir provider (OTP + identifier-changed notifications)
SMS_IR_API_KEY = getenv("SMS_IR_API_KEY", EMPTY_STRING)
SMS_IR_VERIFY_URL = "https://api.sms.ir/v1/send/verify"
# Template ids belong to the SMS.ir account in use — set them per project.
SMS_IR_OTP_TEMPLATE_ID = _optional_int("SMS_IR_OTP_TEMPLATE_ID")
SMS_IR_IDENTIFIER_CHANGED_TEMPLATE_ID = _optional_int(
    "SMS_IR_IDENTIFIER_CHANGED_TEMPLATE_ID"
)
SMS_IR_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "text/plain",
    "x-api-key": SMS_IR_API_KEY,
}

# Google Sign-In
GOOGLE_CLIENT_ID = getenv("GOOGLE_CLIENT_ID", EMPTY_STRING)
