"""Jalali dates in panel templates. Conversion lives in core.services.jalali,
shared with the Django admin columns."""

from datetime import date, datetime

from django import template

from core.services import jalali

register = template.Library()


@register.filter(name="jalali")
def jalali_datetime(value: datetime | date | None) -> str:
    return jalali.format_jalali(value)


@register.filter
def jalali_date(value: datetime | date | None) -> str:
    return jalali.format_jalali_date(value)
