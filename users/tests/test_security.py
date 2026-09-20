"""Brute-force lockout on the credential endpoints: repeated wrong OTPs or
passwords lock the identifier and leave one alert for staff."""

import pytest
from django.conf import settings
from model_bakery import baker
from rest_framework import status

from config import constants
from users.models import SecurityAlert, User
from users.services.identifier_service import Identifier
from users.services.otp_service import OTPService
from users.types import SecurityAlertType

pytestmark = pytest.mark.django_db

OTP_VERIFY_ROUTE = "/api/v1/auth/otp/verify/"
LOGIN_ROUTE = "/api/v1/auth/login/"


def _store_otp(identifier_text: str, otp: str) -> None:
    OTPService._store_otp(Identifier.from_text(identifier_text), otp)


def _fail_otp(api_client, identifier_text: str, times: int):
    for _ in range(times):
        response = api_client.post(
            OTP_VERIFY_ROUTE, {"identifier": identifier_text, "otp": "000000"}
        )
    return response


def _fail_login(api_client, identifier_text: str, times: int):
    for _ in range(times):
        response = api_client.post(
            LOGIN_ROUTE, {"identifier": identifier_text, "password": "wrong-password"}
        )
    return response


class TestOTPLockout:
    def test_verify_otp__when_max_wrong_codes_in_a_row__then_locks_and_alerts(
        self, api_client
    ):
        phone = "+989120000001"
        _store_otp(phone, "123456")

        last_failure = _fail_otp(api_client, phone, constants.MAX_FAILED_ATTEMPTS)
        after_lock = api_client.post(
            OTP_VERIFY_ROUTE, {"identifier": phone, "otp": "123456"}
        )

        # The attempt that trips the lock still answers "invalid": the response
        # must not tell an attacker which try was the last one.
        assert last_failure.status_code == status.HTTP_400_BAD_REQUEST
        assert after_lock.status_code == status.HTTP_429_TOO_MANY_REQUESTS

        alert = SecurityAlert.objects.get()
        assert alert.type == SecurityAlertType.OTP_LOCKOUT
        assert alert.identifier == phone

    def test_verify_otp__when_fewer_wrong_codes_than_max__then_correct_code_works(
        self, api_client
    ):
        phone = "+989120000002"
        _store_otp(phone, "123456")
        _fail_otp(api_client, phone, constants.MAX_FAILED_ATTEMPTS - 1)

        response = api_client.post(
            OTP_VERIFY_ROUTE, {"identifier": phone, "otp": "123456"}
        )

        assert response.status_code == status.HTTP_200_OK
        assert not SecurityAlert.objects.exists()

    def test_verify_otp__when_no_live_code__then_attempts_never_lock(self, api_client):
        phone = "+989120000004"

        # No OTP stored: a late SMS or an already-spent code, not a guess.
        _fail_otp(api_client, phone, constants.MAX_FAILED_ATTEMPTS + 1)
        _store_otp(phone, "123456")
        response = api_client.post(
            OTP_VERIFY_ROUTE, {"identifier": phone, "otp": "123456"}
        )

        assert response.status_code == status.HTTP_200_OK
        assert not SecurityAlert.objects.exists()

    def test_verify_otp__when_success_between_failures__then_counter_starts_over(
        self, api_client
    ):
        phone = "+989120000003"
        _store_otp(phone, "123456")
        _fail_otp(api_client, phone, constants.MAX_FAILED_ATTEMPTS - 1)
        api_client.post(OTP_VERIFY_ROUTE, {"identifier": phone, "otp": "123456"})

        _store_otp(phone, "123456")
        response = _fail_otp(api_client, phone, 1)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not SecurityAlert.objects.exists()


class TestLoginLockout:
    identifier = "locked@example.com"
    password = "correct-horse-battery"

    @pytest.fixture
    def user(self) -> User:
        user = baker.make(User, email=self.identifier, phone=None)
        user.set_password(self.password)
        user.save()
        return user

    def test_login__when_max_wrong_passwords_in_a_row__then_locks_and_alerts(
        self, api_client, user
    ):
        last_failure = _fail_login(
            api_client, self.identifier, constants.MAX_FAILED_ATTEMPTS
        )
        after_lock = api_client.post(
            LOGIN_ROUTE, {"identifier": self.identifier, "password": self.password}
        )

        assert last_failure.status_code == status.HTTP_400_BAD_REQUEST
        assert after_lock.status_code == status.HTTP_429_TOO_MANY_REQUESTS
        assert "access_token" not in after_lock.cookies

        alert = SecurityAlert.objects.get()
        assert alert.type == SecurityAlertType.LOGIN_LOCKOUT
        assert alert.identifier == self.identifier

    def test_login__when_identifier_owns_no_account__then_still_locks(self, api_client):
        unknown = "ghost@example.com"

        _fail_login(api_client, unknown, constants.MAX_FAILED_ATTEMPTS)
        response = api_client.post(
            LOGIN_ROUTE, {"identifier": unknown, "password": "anything"}
        )

        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
        assert SecurityAlert.objects.get().identifier == unknown

    def test_login__when_fewer_wrong_passwords_than_max__then_correct_one_works(
        self, api_client, user
    ):
        _fail_login(api_client, self.identifier, constants.MAX_FAILED_ATTEMPTS - 1)

        response = api_client.post(
            LOGIN_ROUTE, {"identifier": self.identifier, "password": self.password}
        )

        assert response.status_code == status.HTTP_200_OK
        assert not SecurityAlert.objects.exists()


class TestCredentialThrottles:
    def test_post_otp_verify__when_over_the_per_minute_rate__then_throttled(
        self, api_client
    ):
        # Read from settings rather than hardcoded: the rate is tuned for real
        # traffic, and the guarantee under test is that some ceiling exists.
        limit = int(
            settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"]["otp_verify"].split("/")[
                0
            ]
        )

        # Each request uses a fresh identifier, so only the per-IP rate — not
        # the per-identifier lockout — can be what stops it.
        for attempt in range(limit + 1):
            response = api_client.post(
                OTP_VERIFY_ROUTE,
                {"identifier": f"+98912{attempt:06d}", "otp": "000000"},
            )

        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS


class TestLockoutInputHandling:
    def test_login__when_password_field_missing__then_never_locks(self, api_client):
        identifier = "typo@example.com"

        for _ in range(constants.MAX_FAILED_ATTEMPTS + 2):
            response = api_client.post(LOGIN_ROUTE, {"identifier": identifier})

        # A malformed request is a client bug, not a guess — counting it would
        # let anyone lock any account without knowing a thing about it.
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not SecurityAlert.objects.exists()

    def test_login__when_identifier_missing__then_no_alert_for_the_empty_string(
        self, api_client
    ):
        for _ in range(constants.MAX_FAILED_ATTEMPTS + 2):
            api_client.post(LOGIN_ROUTE, {"password": "whatever"})

        assert not SecurityAlert.objects.exists()

    def test_login__when_forwarded_ip_is_not_an_address__then_alert_stores_no_ip(
        self, api_client
    ):
        # X-Forwarded-For is attacker-controlled and the column is Postgres
        # `inet`; garbage must not reach it.
        identifier = "spoofed@example.com"
        baker.make(User, email=identifier, phone=None)

        for _ in range(constants.MAX_FAILED_ATTEMPTS):
            api_client.post(
                LOGIN_ROUTE,
                {"identifier": identifier, "password": "wrong"},
                HTTP_X_FORWARDED_FOR="not-an-ip",
            )

        assert SecurityAlert.objects.get().ip_address is None

    def test_login__when_forwarded_ip_is_valid__then_alert_keeps_the_first_hop(
        self, api_client
    ):
        identifier = "proxied@example.com"
        baker.make(User, email=identifier, phone=None)

        for _ in range(constants.MAX_FAILED_ATTEMPTS):
            api_client.post(
                LOGIN_ROUTE,
                {"identifier": identifier, "password": "wrong"},
                HTTP_X_FORWARDED_FOR="203.0.113.7, 10.0.0.1",
            )

        assert SecurityAlert.objects.get().ip_address == "203.0.113.7"


class TestSendOTPWhileLocked:
    def test_post_otp_send__when_identifier_is_locked__then_refuses_to_spend_an_sms(
        self, api_client
    ):
        phone = "+989120000005"
        _store_otp(phone, "123456")
        _fail_otp(api_client, phone, constants.MAX_FAILED_ATTEMPTS)

        response = api_client.post("/api/v1/auth/otp/send/", {"identifier": phone})

        assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS


class TestOTPCode:
    def test_generate_otp__when_called__then_uses_the_configured_length(self):
        assert len(OTPService._generate_otp()) == constants.OTP_CODE_LENGTH
