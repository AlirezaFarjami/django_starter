"""Admin building blocks shared by the app admins."""

from collections.abc import Callable
from typing import Any

from django.contrib import admin
from django.db.models import Model

from core.services.jalali import format_jalali


def jalali_column(field_name: str, description: str) -> Callable[[Any, Model], str]:
    """A Jalali stand-in for a datetime column, for `list_display` and
    `readonly_fields`.

    Admin renders DateTimeFields through `django.contrib.admin.utils`, which is
    Gregorian-only and offers no formatting hook, so a display method is the
    seam. Sorting still runs on the real column.
    """

    @admin.display(description=description, ordering=field_name)
    def column(self: Any, obj: Model) -> str:
        return format_jalali(getattr(obj, field_name))

    return column
