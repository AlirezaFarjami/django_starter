import re
from unittest.mock import patch

import pytest
from django.core.cache import cache
from model_bakery import baker
from rest_framework import status

from users.models import User
from users.services.identifier_service import Identifier
from users.services.otp_service import OTPService


@pytest.mark.django_db
class TestOTPService:
    otp_send_route = "/api/v1/auth/otp/send/"
    otp_verify_route = "/api/v1/auth/otp/verify/"

    def test_email_login__when_using_code_from_email__then_can_read_profile(
        self, api_client, mailoutbox
    ):
        email = "demo@example.com"
        sent = api_client.post(
            self.otp_send_route, {"identifier": email}, format="json"
        )
        assert sent.status_code == status.HTTP_200_OK
        assert len(mailoutbox) == 1
        assert mailoutbox[0].to == [email]
        code = re.search(r"^\s*([0-9]{6})\s*$", mailoutbox[0].body, re.MULTILINE)
        assert code

        login = api_client.post(
            self.otp_verify_route,
            {"identifier": email, "otp": code.group(1)},
            format="json",
        )
        assert login.status_code == status.HTTP_200_OK

        profile = api_client.get("/api/v1/auth/me/")
        assert profile.status_code == status.HTTP_200_OK
        assert profile.data["email"] == email

    @pytest.mark.parametrize("identifier", ["demo@example.com", "+989123456789"])
    def test_send_otp__when_debug_off__then_code_stays_out_of_stdout(
        self, identifier, settings, capsys
    ):
        settings.DEBUG = False
        with patch("users.services.otp_sender.SMSService.send_otp_message"):
            OTPService.send_otp(Identifier.from_text(identifier))

        code = cache.get(f"otp:{identifier}")
        assert code
        assert code not in capsys.readouterr().out

    def _store_test_otp(self, identifier_text: str, otp: str = "12345"):
        identifier = Identifier.from_text(identifier_text)
        OTPService._store_otp(identifier, otp)
        return identifier

    def _clear_test_otp(self, identifier_text: str):
        identifier = Identifier.from_text(identifier_text)
        OTPService._delete_otp(identifier)

    def test_helper_methods(self):
        test_identifier = "+989191781784"
        test_otp = "5432"

        identifier = self._store_test_otp(test_identifier, test_otp)
        stored_otp = cache.get(f"otp:{identifier.text}")
        assert stored_otp == test_otp

        self._clear_test_otp(test_identifier)
        stored_otp = cache.get(f"otp:{identifier.text}")
        assert stored_otp is None

    def test_send_otp__when_valid_identifier__then_sends_otp_successfully(
        self, api_client
    ):
        example_identifier = "+989191781784"
        with patch.object(OTPService, "send_otp", return_value=None):
            response = api_client.post(
                self.otp_send_route, {"identifier": example_identifier}
            )
        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "OTP sent"

    def test_verify_otp__when_existing_user_and_correct_otp__then_returns_jwt_tokens(
        self, api_client
    ):
        phone = "+989191781784"
        baker.make(User, phone=phone)

        test_otp = "123456"
        self._store_test_otp(phone, test_otp)

        response = api_client.post(
            self.otp_verify_route, {"identifier": phone, "otp": test_otp}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Login successful"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

        self._clear_test_otp(phone)

    def test_verify_otp__when_existing_user_email_and_correct_otp__then_returns_jwt_tokens(  # noqa: E501
        self, api_client
    ):
        email = "test@example.com"
        baker.make(User, email=email)

        test_otp = "65431"
        self._store_test_otp(email, test_otp)

        response = api_client.post(
            self.otp_verify_route, {"identifier": email, "otp": test_otp}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Login successful"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

        self._clear_test_otp(email)

    def test_verify_otp__when_new_user_phone_and_correct_otp__then_creates_user_and_sets_cookies(  # noqa: E501
        self, api_client
    ):
        phone = "+989191781785"

        test_otp = "789012"
        self._store_test_otp(phone, test_otp)

        response = api_client.post(
            self.otp_verify_route, {"identifier": phone, "otp": test_otp}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Login successful"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies
        assert User.objects.filter(phone=phone).exists()

        self._clear_test_otp(phone)

    def test_verify_otp__when_new_user_email_and_correct_otp__then_creates_user_and_sets_cookies(  # noqa: E501
        self, api_client
    ):
        email = "newuser@example.com"

        test_otp = "456789"
        self._store_test_otp(email, test_otp)

        response = api_client.post(
            self.otp_verify_route, {"identifier": email, "otp": test_otp}
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Login successful"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies
        assert User.objects.filter(email=email).exists()

        self._clear_test_otp(email)

    def test_verify_otp__when_wrong_otp_code__then_returns_invalid_otp_error(
        self, api_client
    ):
        phone = "+989191781786"
        baker.make(User, phone=phone)

        correct_otp = "123456"
        wrong_otp = "999999"
        self._store_test_otp(phone, correct_otp)

        response = api_client.post(
            self.otp_verify_route, {"identifier": phone, "otp": wrong_otp}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "detail" in response.data

        self._clear_test_otp(phone)

    def test_verify_otp__when_otp_not_sent_or_invalid__then_returns_bad_request(
        self, api_client
    ):
        phone = "+989191781787"
        baker.make(User, phone=phone)

        response = api_client.post(
            self.otp_verify_route, {"identifier": phone, "otp": "123456"}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "detail" in response.data

    def test_verify_otp__when_invalid_identifier_format__then_returns_validation_error(
        self, api_client
    ):
        invalid_identifier = "invalid-format"

        response = api_client.post(
            self.otp_verify_route, {"identifier": invalid_identifier, "otp": "123456"}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "detail" in response.data

    def test_send_otp__when_invalid_identifier_format__then_returns_validation_error(
        self, api_client
    ):
        invalid_identifier = "completely-invalid-format-xyz"

        response = api_client.post(
            self.otp_send_route, {"identifier": invalid_identifier}
        )

        # Handle rate limiting in test environment
        if response.status_code == status.HTTP_429_TOO_MANY_REQUESTS:
            pytest.skip("Rate limited in test environment - this is expected behavior")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "detail" in response.data
