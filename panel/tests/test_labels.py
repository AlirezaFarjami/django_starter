"""The panel speaks Persian, never the model's English choice labels."""

import pytest
from django.urls import reverse
from model_bakery import baker

from panel import vocabulary
from users.types import SecurityAlertType

pytestmark = pytest.mark.django_db


def test_labels__when_value_is_unknown__then_returned_as_is():
    assert vocabulary.security_alert_label("mfa_lockout") == "mfa_lockout"


def test_get_alert_list__when_rendered__then_shows_persian_not_choice_labels(
    staff_client,
):
    baker.make("users.SecurityAlert", type=SecurityAlertType.OTP_LOCKOUT)

    body = staff_client.get(reverse("panel:alert-list")).content.decode()

    assert vocabulary.security_alert_label(SecurityAlertType.OTP_LOCKOUT) in body
    for _, english in SecurityAlertType.choices:
        assert english not in body
