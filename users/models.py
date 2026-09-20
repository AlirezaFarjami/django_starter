from django.contrib.auth.models import AbstractUser
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import models

from core.mixins import UuidMixin
from core.services.validators import validate_phone
from users.types import SecurityAlertType


class User(UuidMixin, AbstractUser):
    username = models.CharField(
        max_length=150,
        unique=True,
        blank=True,
        null=True,
        validators=[UnicodeUsernameValidator()],
        verbose_name="username",
    )
    email = models.EmailField(unique=True, blank=True, null=True)
    phone = models.CharField(
        max_length=13, unique=True, blank=True, null=True, validators=[validate_phone]
    )
    google_id = models.CharField(max_length=64, unique=True, null=True, blank=True)

    # TODO: find a better way to deal with empty string in django
    def save(self, *args, **kwargs):
        if self.email == "":
            self.email = None
        if self.phone == "":
            self.phone = None
        if not self.username:
            self.username = str(self.id)
        super().save(*args, **kwargs)


class SecurityAlert(UuidMixin):
    """One lockout, written for staff to read in the panel.

    Only the lockout is stored, not every failed attempt: the counting happens
    in the cache, so a password-guessing run costs one row, not thousands. The
    identifier is kept as typed — it may belong to no account at all.
    """

    type = models.CharField(
        max_length=32, choices=SecurityAlertType.choices, verbose_name="نوع هشدار"
    )
    identifier = models.CharField(max_length=150, verbose_name="شناسه (ایمیل/تلفن)")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="زمان")

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "هشدار امنیتی"
        verbose_name_plural = "هشدارهای امنیتی"

    def __str__(self) -> str:
        return f"{self.type}: {self.identifier}"
