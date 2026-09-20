"""Tests for refresh token blacklisting behavior across auth endpoints."""

from unittest.mock import patch

import pytest
from model_bakery import baker
from rest_framework import status

from users.models import User
from users.services.otp_service import OTPService


def _get_refresh_token_value(cookie_jar, name: str = "refresh_token") -> str:
    """Extract refresh token string from response cookies."""
    return cookie_jar[name].value


def _clear_refresh_cookie(api_client) -> None:
    """Remove refresh_token from client cookies so we can send a specific token in body."""
    if "refresh_token" in api_client.cookies:
        del api_client.cookies["refresh_token"]


def _login(api_client, login_route: str, identifier: str, password: str):
    response = api_client.post(
        login_route,
        {"identifier": identifier, "password": password},
    )
    assert response.status_code == status.HTTP_200_OK
    return response


@pytest.mark.django_db
class TestTokenRefreshBlacklist:
    """Token refresh blacklists the used token when ROTATE_REFRESH_TOKENS + BLACKLIST_AFTER_ROTATION."""

    refresh_route = "/api/v1/auth/refresh/"
    login_route = "/api/v1/auth/login/"

    def test_refresh__when_reusing_same_refresh_token_after_rotation__then_returns_401(
        self, api_client
    ):
        email = "refreshblacklist@example.com"
        password = "securepass123"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        login_response = _login(api_client, self.login_route, email, password)
        old_refresh_token = _get_refresh_token_value(login_response.cookies)

        first_refresh = api_client.post(self.refresh_route)
        assert first_refresh.status_code == status.HTTP_200_OK

        _clear_refresh_cookie(api_client)
        second_refresh = api_client.post(
            self.refresh_route,
            {"refresh": old_refresh_token},
            format="json",
        )

        assert second_refresh.status_code == status.HTTP_401_UNAUTHORIZED
        assert second_refresh.data["detail"] == "Token is invalid or expired"


@pytest.mark.django_db
class TestPasswordChangeCompleteBlacklist:
    """Password change complete blacklists all existing refresh tokens for the user."""

    complete_route = "/api/v1/auth/password-change/complete/"
    refresh_route = "/api/v1/auth/refresh/"
    login_route = "/api/v1/auth/login/"
    request_otp_route = "/api/v1/auth/password-change/request-otp/"
    verify_otp_route = "/api/v1/auth/password-change/verify-otp/"

    def _complete_password_change_flow(
        self, api_client, email: str, old_password: str, new_password: str
    ):
        _login(api_client, self.login_route, email, old_password)

        test_otp = "123456"

        def mock_send_otp(identifier):
            OTPService._store_otp(identifier, test_otp)

        with patch.object(OTPService, "send_otp", side_effect=mock_send_otp):
            api_client.post(self.request_otp_route, {"channel": "email"})

        api_client.post(self.verify_otp_route, {"otp": test_otp})
        return api_client.post(self.complete_route, {"new_password": new_password})

    def test_refresh__when_using_old_token_after_password_change_complete__then_returns_401(
        self, api_client
    ):
        email = "pwdcomplete@example.com"
        old_password = "oldpass123"
        new_password = "newpass456"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(old_password)
        user.save()

        login_response = _login(api_client, self.login_route, email, old_password)
        refresh_token_before_change = _get_refresh_token_value(login_response.cookies)

        complete_response = self._complete_password_change_flow(
            api_client, email, old_password, new_password
        )
        assert complete_response.status_code == status.HTTP_200_OK

        _clear_refresh_cookie(api_client)
        refresh_response = api_client.post(
            self.refresh_route,
            {"refresh": refresh_token_before_change},
            format="json",
        )

        assert refresh_response.status_code == status.HTTP_401_UNAUTHORIZED
        assert refresh_response.data["detail"] == "Token is invalid or expired"

    def test_refresh__when_using_new_token_after_password_change_complete__then_succeeds(
        self, api_client
    ):
        email = "pwdcompletenew@example.com"
        old_password = "oldpass123"
        new_password = "newpass456"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(old_password)
        user.save()

        complete_response = self._complete_password_change_flow(
            api_client, email, old_password, new_password
        )
        assert complete_response.status_code == status.HTTP_200_OK
        assert "refresh_token" in complete_response.cookies

        refresh_response = api_client.post(self.refresh_route)
        assert refresh_response.status_code == status.HTTP_200_OK
        assert "access_token" in refresh_response.cookies


@pytest.mark.django_db
class TestPasswordChangeWithOldPasswordBlacklist:
    """Password change with old password blacklists all existing refresh tokens for the user."""

    password_change_route = "/api/v1/auth/password-change/with-old-password/"
    refresh_route = "/api/v1/auth/refresh/"
    login_route = "/api/v1/auth/login/"

    def test_refresh__when_using_old_token_after_password_change_with_old_password__then_returns_401(
        self, api_client
    ):
        email = "pwdold@example.com"
        old_password = "OldPass123!"
        new_password = "NewPass456!"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(old_password)
        user.save()

        login_response = _login(api_client, self.login_route, email, old_password)
        refresh_token_before_change = _get_refresh_token_value(login_response.cookies)

        change_response = api_client.post(
            self.password_change_route,
            {"old_password": old_password, "new_password": new_password},
        )
        assert change_response.status_code == status.HTTP_200_OK

        _clear_refresh_cookie(api_client)
        refresh_response = api_client.post(
            self.refresh_route,
            {"refresh": refresh_token_before_change},
            format="json",
        )

        assert refresh_response.status_code == status.HTTP_401_UNAUTHORIZED
        assert refresh_response.data["detail"] == "Token is invalid or expired"

    def test_refresh__when_using_new_token_after_password_change_with_old_password__then_succeeds(
        self, api_client
    ):
        email = "pwdoldnew@example.com"
        old_password = "OldPass123!"
        new_password = "NewPass456!"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(old_password)
        user.save()

        _login(api_client, self.login_route, email, old_password)

        change_response = api_client.post(
            self.password_change_route,
            {"old_password": old_password, "new_password": new_password},
        )
        assert change_response.status_code == status.HTTP_200_OK
        assert "refresh_token" in change_response.cookies

        refresh_response = api_client.post(self.refresh_route)
        assert refresh_response.status_code == status.HTTP_200_OK
        assert "access_token" in refresh_response.cookies
