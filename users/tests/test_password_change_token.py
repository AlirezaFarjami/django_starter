from unittest.mock import patch

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from config.constants import PASSWORD_RESET_TOKEN_COOKIE_NAME
from users.models import User
from users.services.identifier_service import Identifier
from users.services.jwt_service import JWTService
from users.services.otp_service import OTPService
from users.v1.permissions import HasPasswordChangeToken


@pytest.mark.django_db
class TestPasswordChangeFlow:
    request_otp_route = "/api/v1/auth/password-change/request-otp/"
    verify_otp_route = "/api/v1/auth/password-change/verify-otp/"
    complete_route = "/api/v1/auth/password-change/complete/"
    login_route = "/api/v1/auth/login/"

    def _login(self, api_client, email: str, password: str):
        response = api_client.post(
            self.login_route,
            {"identifier": email, "password": password},
        )
        assert response.status_code == status.HTTP_200_OK
        return response

    def test_password_change_full_flow__email_channel(self, api_client):
        """Request OTP → verify OTP → complete password change (email channel)."""
        email = "pwdchange@example.com"
        old_password = "oldpass123"
        new_password = "newpass456"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(old_password)
        user.save()

        self._login(api_client, email, old_password)

        # Mock send_otp to store a known OTP without hitting real API
        test_otp = "123456"

        def mock_send_otp(identifier):
            OTPService._store_otp(identifier, test_otp)

        with patch.object(OTPService, "send_otp", side_effect=mock_send_otp):
            r1 = api_client.post(self.request_otp_route, {"channel": "email"})

        assert r1.status_code == status.HTTP_200_OK
        assert r1.data["message"] == "OTP sent"

        r2 = api_client.post(self.verify_otp_route, {"otp": test_otp})
        assert r2.status_code == status.HTTP_200_OK
        assert PASSWORD_RESET_TOKEN_COOKIE_NAME in r2.cookies

        r3 = api_client.post(self.complete_route, {"new_password": new_password})
        assert r3.status_code == status.HTTP_200_OK
        assert r3.data["message"] == "Password changed successfully"

        user.refresh_from_db()
        assert user.check_password(new_password) is True
        assert user.check_password(old_password) is False

    def test_password_change_full_flow__phone_channel(self, api_client):
        """Request OTP → verify OTP → complete password change (phone channel)."""
        phone = "+989191781789"
        old_password = "oldpass123"
        new_password = "newpass456"
        baker.make(User, phone=phone)
        user = User.objects.get(phone=phone)
        user.set_password(old_password)
        user.save()

        self._login(api_client, phone, old_password)

        test_otp = "654321"

        def mock_send_otp(identifier):
            OTPService._store_otp(identifier, test_otp)

        with patch.object(OTPService, "send_otp", side_effect=mock_send_otp):
            r1 = api_client.post(self.request_otp_route, {"channel": "phone"})

        assert r1.status_code == status.HTTP_200_OK
        assert r1.data["message"] == "OTP sent"

        r2 = api_client.post(self.verify_otp_route, {"otp": test_otp})
        assert r2.status_code == status.HTTP_200_OK
        assert PASSWORD_RESET_TOKEN_COOKIE_NAME in r2.cookies

        r3 = api_client.post(self.complete_route, {"new_password": new_password})
        assert r3.status_code == status.HTTP_200_OK
        assert r3.data["message"] == "Password changed successfully"

        user.refresh_from_db()
        assert user.check_password(new_password) is True
        assert user.check_password(old_password) is False

    def test_password_change_full_flow__user_without_existing_password__sets_password(
        self, api_client
    ):
        """User with no password uses OTP flow to set first password; then can login."""
        email = "nopassword@example.com"
        new_password = "firstpass456"
        user = baker.make(User, email=email)
        user.set_unusable_password()
        user.save()

        # Log in via OTP (user has no password)
        login_otp = "111222"
        OTPService._store_otp(Identifier.from_text(email), login_otp)
        login_response = api_client.post(
            "/api/v1/auth/otp/verify/", {"identifier": email, "otp": login_otp}
        )
        assert login_response.status_code == status.HTTP_200_OK
        assert "access_token" in login_response.cookies

        # Request OTP for password change (email channel)
        test_otp = "333444"

        def mock_send_otp(identifier):
            OTPService._store_otp(identifier, test_otp)

        with patch.object(OTPService, "send_otp", side_effect=mock_send_otp):
            r1 = api_client.post(self.request_otp_route, {"channel": "email"})

        assert r1.status_code == status.HTTP_200_OK
        assert r1.data["message"] == "OTP sent"

        r2 = api_client.post(self.verify_otp_route, {"otp": test_otp})
        assert r2.status_code == status.HTTP_200_OK
        assert PASSWORD_RESET_TOKEN_COOKIE_NAME in r2.cookies

        r3 = api_client.post(self.complete_route, {"new_password": new_password})
        assert r3.status_code == status.HTTP_200_OK
        assert r3.data["message"] == "Password changed successfully"

        user.refresh_from_db()
        assert user.check_password(new_password) is True

        # User can now login with the new password
        login_with_password = api_client.post(
            self.login_route, {"identifier": email, "password": new_password}
        )
        assert login_with_password.status_code == status.HTTP_200_OK
        assert "access_token" in login_with_password.cookies

    def test_password_change_complete__without_temp_token__denied(self, api_client):
        """Complete requires valid password-change temp token."""
        email = "nopwd@example.com"
        password = "pass123"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        self._login(api_client, email, password)

        response = api_client.post(
            self.complete_route,
            {"new_password": "newpass789"},
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
class TestPasswordChangeTempToken:
    def test_get_and_validate_password_reset_temp_token_roundtrip(self):
        user = baker.make(User)

        token = JWTService.get_password_reset_temp_token(user)
        data = JWTService.validate_password_reset_temp_token(token)

        assert data["scope"] == "password_change_only"
        assert data["sub"] == str(user.id)

    def test_has_password_change_token_permission__when_valid_cookie__then_allows(
        self,
    ):
        user = baker.make(User)
        token = JWTService.get_password_reset_temp_token(user)

        factory = APIRequestFactory()
        request = factory.post("/dummy-password-change-complete/")
        request.user = user
        request.COOKIES[PASSWORD_RESET_TOKEN_COOKIE_NAME] = token

        perm = HasPasswordChangeToken()
        assert perm.has_permission(request, view=APIView()) is True

    def test_has_password_change_token_permission__when_missing_cookie__then_denies(
        self,
    ):
        user = baker.make(User)

        factory = APIRequestFactory()
        request = factory.post("/dummy-password-change-complete/")
        request.user = user

        perm = HasPasswordChangeToken()
        assert perm.has_permission(request, view=APIView()) is False
