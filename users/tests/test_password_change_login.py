import pytest
from model_bakery import baker
from rest_framework import status

from users.models import User


@pytest.mark.django_db
class TestPasswordChangeLoggedIn:
    password_change_route = "/api/v1/auth/password-change/with-old-password/"
    login_route = "/api/v1/auth/login/"

    def _login(self, api_client, email: str, password: str):
        response = api_client.post(
            self.login_route,
            {"identifier": email, "password": password},
        )
        assert response.status_code == status.HTTP_200_OK
        return response

    def test_password_change__old_password_correct__success(self, api_client):
        email = "changeme@example.com"
        old_password = "OldPass123!"
        new_password = "NewPass456!"

        user = baker.make(User, email=email)
        user.set_password(old_password)
        user.save()

        # login first (sets JWT cookies)
        self._login(api_client, email, old_password)

        response = api_client.post(
            self.password_change_route,
            {
                "old_password": old_password,
                "new_password": new_password,
            },
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["message"] == "Password changed successfully"

        user.refresh_from_db()
        assert user.check_password(new_password) is True
        assert user.check_password(old_password) is False

    def test_password_change__old_password_wrong__fails(self, api_client):
        email = "wrongold@example.com"
        old_password = "CorrectOld123!"
        wrong_old_password = "WrongOld123!"
        new_password = "NewPass456!"

        user = baker.make(User, email=email)
        user.set_password(old_password)
        user.save()

        self._login(api_client, email, old_password)

        response = api_client.post(
            self.password_change_route,
            {
                "old_password": wrong_old_password,
                "new_password": new_password,
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "old_password" in response.data

    def test_password_change__unauthenticated__denied(self, api_client):
        response = api_client.post(
            self.password_change_route,
            {
                "old_password": "anything",
                "new_password": "NewPass123!",
            },
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
