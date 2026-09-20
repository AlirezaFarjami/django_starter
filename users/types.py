from typing import Protocol
from uuid import UUID

from django.db import models


class SecurityAlertType(models.TextChoices):
    """What tripped a lockout. Values are the API/log vocabulary; the panel
    labels them in Persian (panel.vocabulary)."""

    OTP_LOCKOUT = "otp_lockout", "OTP lockout"
    LOGIN_LOCKOUT = "login_lockout", "Password login lockout"


class AuthenticatedUser(Protocol):
    id: UUID
    email: str | None
    phone: str | None

    def set_password(self, raw_password: str) -> None: ...
    def save(self, *args, **kwargs) -> None: ...
