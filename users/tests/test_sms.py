from unittest.mock import Mock

import pytest
from django.core.cache import cache

from users.models import User
from users.services.identifier_service import Identifier
from users.services.notifier import Notifier

PHONE = "+989123456789"
SEND = "/api/v1/auth/otp/send/"


@pytest.fixture
def backend(settings, monkeypatch):
    send = Mock(return_value=True)
    settings.SMS_BACKEND = f"{__name__}.send_sms"
    monkeypatch.setattr(settings.SMS_BACKEND, send, raising=False)
    return send


@pytest.mark.django_db
def test_phone_login__when_backend_accepts__then_delivered_code_works(
    api_client, backend
):
    response = api_client.post(SEND, {"identifier": PHONE})
    assert response.status_code == 200
    code = backend.call_args.kwargs["variables"]["code"]
    backend.assert_called_once_with(phone=PHONE, event="otp", variables={"code": code})
    login = api_client.post(
        "/api/v1/auth/otp/verify/", {"identifier": PHONE, "otp": code}
    )
    assert login.status_code == 200
    assert "access_token" in login.cookies


@pytest.mark.django_db
@pytest.mark.parametrize("failure", ["disabled", "bad_path", "rejected", "timeout"])
def test_send_otp__when_unavailable__then_no_code_cached(
    api_client, backend, settings, failure, caplog
):
    if failure == "disabled":
        settings.SMS_BACKEND = ""
    elif failure == "bad_path":
        settings.SMS_BACKEND = "missing_module.send"
    elif failure == "timeout":
        backend.side_effect = TimeoutError("private provider data")
    else:
        backend.return_value = False

    response = api_client.post(SEND, {"identifier": PHONE})
    assert response.status_code == 503
    assert response.json() == {"detail": "SMS send failed"}
    assert cache.get(f"otp:{PHONE}") is None
    assert "private provider data" not in caplog.text


@pytest.mark.parametrize("accepted", [True, False])
def test_notify__when_phone_changes__then_attempts_delivery_to_previous_phone(
    backend, accepted
):
    backend.return_value = accepted
    user = User(phone=PHONE)
    new_phone = "+989121111111"
    notify = Notifier.notify(Identifier.from_text(new_phone), user)
    user.phone = new_phone
    notify()
    backend.assert_called_once_with(
        phone=PHONE,
        event="identifier_changed",
        variables={"identifier_type": "phone", "new_identifier": new_phone},
    )


def test_notify__when_adding_first_email__then_notifies_existing_phone(backend):
    user = User(phone=PHONE)
    email = "demo@example.com"
    notify = Notifier.notify(Identifier.from_text(email), user)
    user.email = email
    notify()
    backend.assert_called_once_with(
        phone=PHONE,
        event="identifier_changed",
        variables={"identifier_type": "email", "new_identifier": email},
    )
