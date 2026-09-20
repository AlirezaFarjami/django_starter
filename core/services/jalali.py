"""Jalali (Shamsi) rendering of stored datetimes, for the staff surfaces.

Storage and the API stay Gregorian/UTC (`USE_TZ`, `TIME_ZONE`); only what a
person reads is converted. Tehran is applied here explicitly rather than
trusting the active timezone, because a UTC-rendered Jalali date is wrong for
3.5 hours of every day — 20:45 UTC is already tomorrow in Tehran, and a date
that is off by one day is not visibly wrong to the reader.
"""

import zoneinfo
from datetime import date, datetime

import jdatetime
from django.utils import timezone

TEHRAN = zoneinfo.ZoneInfo("Asia/Tehran")

DATETIME_FORMAT = "%Y/%m/%d %H:%M"
DATE_FORMAT = "%Y/%m/%d"


def format_jalali(value: datetime | date | None, fmt: str = DATETIME_FORMAT) -> str:
    """Jalali text for a stored date/datetime, empty for None so a template's
    `default` filter can supply the placeholder."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        if timezone.is_naive(value):
            value = timezone.make_aware(value, timezone.get_default_timezone())
        return jdatetime.datetime.fromgregorian(
            datetime=value.astimezone(TEHRAN)
        ).strftime(fmt)
    return jdatetime.date.fromgregorian(date=value).strftime(fmt)


def format_jalali_date(value: datetime | date | None) -> str:
    return format_jalali(value, DATE_FORMAT)
