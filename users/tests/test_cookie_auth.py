import pytest
from model_bakery import baker
from rest_framework import status

from users.models import User


@pytest.mark.django_db
class TestCookieJWTAuthentication:
    login_route = "/api/v1/auth/login/"
    me_route = "/api/v1/auth/me/"

    def test_me__without_auth__returns_401_or_403(self, api_client):
        response = api_client.get(self.me_route)
        assert response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN,
        )

    def test_me__with_access_token_cookie__returns_user_info(self, api_client):
        email = "cookieuser@example.com"
        password = "securepass123"

        baker.make(User, email=email)
        user = User.objects.get(email=email)
        user.set_password(password)
        user.save()

        # Login to set cookies
        login_response = api_client.post(
            self.login_route,
            {"identifier": email, "password": password},
        )
        assert login_response.status_code == status.HTTP_200_OK
        assert "access_token" in login_response.cookies

        # Subsequent request should be authenticated via cookie
        response = api_client.get(self.me_route)
        assert response.status_code == status.HTTP_200_OK
        assert response.data.get("email") == email
