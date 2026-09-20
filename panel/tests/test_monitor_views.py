"""What the panel's pages actually put in front of staff."""

import uuid

import pytest
from django.urls import reverse
from model_bakery import baker

from users.types import SecurityAlertType

pytestmark = pytest.mark.django_db


def test_get_dashboard__when_users_and_alerts_exist__then_shows_totals(
    staff_client, monitored_user
):
    baker.make("users.SecurityAlert", type=SecurityAlertType.LOGIN_LOCKOUT)

    stats = staff_client.get(reverse("panel:dashboard")).context["stats"]

    # The staff account of staff_client counts too.
    assert stats["users_total"] == 2
    assert stats["alerts_total"] == 1


def test_get_user_list__when_searched_by_email__then_matches(
    staff_client, monitored_user
):
    found = staff_client.get(reverse("panel:user-list"), {"q": "watched@"})
    missed = staff_client.get(reverse("panel:user-list"), {"q": "nobody@"})

    assert [user.pk for user in found.context["users"]] == [monitored_user.pk]
    assert list(missed.context["users"]) == []


def test_get_user_list__when_searched_by_id__then_matches(staff_client, monitored_user):
    response = staff_client.get(
        reverse("panel:user-list"), {"q": str(monitored_user.pk)}
    )

    assert [user.pk for user in response.context["users"]] == [monitored_user.pk]


def test_get_user_detail__when_id_unknown__then_404(staff_client):
    response = staff_client.get(reverse("panel:user-detail", args=[uuid.uuid4()]))

    assert response.status_code == 404


def test_get_alert_list__when_alerts_exist__then_newest_first(staff_client):
    older = baker.make("users.SecurityAlert", identifier="first@example.com")
    newer = baker.make("users.SecurityAlert", identifier="second@example.com")

    alerts = list(staff_client.get(reverse("panel:alert-list")).context["alerts"])

    assert [alert.pk for alert in alerts] == [newer.pk, older.pk]
