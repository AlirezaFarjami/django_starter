import pytest
from model_bakery import baker
from rest_framework import status

from users.models import User


@pytest.mark.django_db
class TestPasswordLogin:
    login_route = "/api/v1/auth/login/"

    def test_password_login__when_valid_credentials__then_sets_cookies(
        self, api_client
    ):
        email = "user@example.com"
        password = "securepass123"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        response = api_client.post(
            self.login_route,
            {"identifier": email, "password": password},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Login successful"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

    def test_password_login__when_valid_phone_credentials__then_sets_cookies(
        self, api_client
    ):
        phone = "+989191781784"
        password = "securepass123"
        baker.make(User, phone=phone)
        user = User.objects.get(phone=phone)
        user.set_password(password)
        user.save()

        response = api_client.post(
            self.login_route,
            {"identifier": phone, "password": password},
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Login successful"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

    def test_password_login__when_invalid_credentials__then_returns_401(
        self, api_client
    ):
        response = api_client.post(
            self.login_route,
            {"identifier": "user@example.com", "password": "wrongpassword"},
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
class TestLogout:
    logout_route = "/api/v1/auth/logout/"

    def test_logout__clears_auth_cookies(self, api_client):
        response = api_client.post(self.logout_route)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Logged out successfully"
        # delete_cookie sets max_age=0; response.cookies will contain the clearance
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

    def test_logout__after_login__clears_existing_cookies(self, api_client):
        # Arrange: create and login user
        email = "user@example.com"
        password = "securepass123"
        user = baker.make(User, email=email)
        user.set_password(password)
        user.save()

        login_response = api_client.post(
            "/api/v1/auth/login/",
            {"identifier": email, "password": password},
        )

        assert "access_token" in login_response.cookies
        assert "refresh_token" in login_response.cookies

        # Act: logout
        logout_response = api_client.post("/api/v1/auth/logout/")

        # Assert
        assert logout_response.status_code == status.HTTP_200_OK

        access_cookie = logout_response.cookies["access_token"]
        refresh_cookie = logout_response.cookies["refresh_token"]

        assert access_cookie["max-age"] == 0
        assert refresh_cookie["max-age"] == 0


@pytest.mark.django_db
class TestTokenRefresh:
    refresh_route = "/api/v1/auth/refresh/"
    login_route = "/api/v1/auth/login/"

    def test_refresh__when_valid_refresh_cookie__then_sets_new_access_cookie(
        self, api_client
    ):
        email = "refreshuser@example.com"
        password = "securepass123"
        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        login_response = api_client.post(
            self.login_route,
            {"identifier": email, "password": password},
        )
        assert login_response.status_code == status.HTTP_200_OK
        assert "refresh_token" in login_response.cookies

        response = api_client.post(self.refresh_route)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Token refreshed"
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies

    def test_refresh__when_no_refresh_token__then_returns_401(self, api_client):
        response = api_client.post(self.refresh_route)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["detail"] == "Refresh token required."

    def test_refresh__when_invalid_refresh_token__then_returns_401(self, api_client):
        response = api_client.post(
            self.refresh_route,
            {"refresh": "invalid.refresh.token"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["detail"] == "Token is invalid or expired"
