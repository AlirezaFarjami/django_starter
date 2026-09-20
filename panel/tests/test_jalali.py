"""Staff-facing datetimes read as Tehran-local Jalali, on both the panel and
the Django admin, while storage stays UTC."""

from datetime import UTC, datetime, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from core.services.jalali import TEHRAN, format_jalali, format_jalali_date
from panel.vocabulary import duration_label

pytestmark = pytest.mark.django_db


def test_format_jalali__when_utc_evening__then_uses_the_next_tehran_day():
    # 20:45 UTC is 00:15 the next day in Tehran (+03:30).
    stored = datetime(2026, 8, 13, 20, 45, tzinfo=UTC)

    assert format_jalali(stored) == "1405/05/23 00:15"
    assert format_jalali_date(stored) == "1405/05/23"


def test_format_jalali__when_value_is_none__then_empty_so_templates_default():
    assert format_jalali(None) == ""


def test_duration_label__when_under_a_day__then_hours_and_minutes():
    start = datetime(2026, 8, 13, 9, 0, tzinfo=UTC)

    assert duration_label(start, start + timedelta(minutes=25)) == "25 دقیقه"
    assert duration_label(start, start + timedelta(hours=2, minutes=5)) == (
        "2 ساعت و 5 دقیقه"
    )
    assert duration_label(start, start + timedelta(seconds=41)) == "41 ثانیه"


def test_get_user_list__when_rendered__then_dates_are_jalali(
    staff_client, monitored_user
):
    body = staff_client.get(reverse("panel:user-list")).content.decode()

    assert format_jalali_date(monitored_user.date_joined) in body
    assert monitored_user.date_joined.strftime("%Y-%m-%d") not in body


def test_get_admin_user_list__when_rendered__then_dates_are_jalali(
    staff_client, admin_user, monitored_user
):
    staff_client.force_login(admin_user)

    body = staff_client.get(reverse("admin:users_user_changelist")).content.decode()

    assert format_jalali(monitored_user.date_joined) in body


def test_operator_timezone__when_admin_request__then_tehran_is_active(
    staff_client, admin_user
):
    staff_client.force_login(admin_user)

    staff_client.get(reverse("admin:index"))

    assert timezone.get_current_timezone() == TEHRAN


def test_operator_timezone__when_api_request__then_utc_stays_active(client):
    client.get("/api/v1/health/")

    assert timezone.get_current_timezone_name() == "UTC"
