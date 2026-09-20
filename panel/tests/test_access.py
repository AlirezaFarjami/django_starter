"""The whole panel is staff-only: anonymous and non-staff sessions are pushed
to the admin login and never see monitoring data."""

import pytest
from django.urls import reverse
from model_bakery import baker

PAGE_NAMES = [
    "panel:dashboard",
    "panel:user-list",
    "panel:alert-list",
]


@pytest.mark.django_db
@pytest.mark.parametrize("page_name", PAGE_NAMES)
def test_get_page__when_anonymous__then_redirects_to_admin_login(client, page_name):
    response = client.get(reverse(page_name))

    assert response.status_code == 302
    assert response.url.startswith(reverse("admin:login"))


@pytest.mark.django_db
@pytest.mark.parametrize("page_name", PAGE_NAMES)
def test_get_page__when_non_staff_user__then_redirects_to_admin_login(
    client, page_name
):
    client.force_login(baker.make("users.User", is_staff=False))

    response = client.get(reverse(page_name))

    assert response.status_code == 302
    assert response.url.startswith(reverse("admin:login"))


@pytest.mark.django_db
@pytest.mark.parametrize("page_name", PAGE_NAMES)
def test_get_page__when_staff__then_renders(staff_client, page_name):
    response = staff_client.get(reverse(page_name))

    assert response.status_code == 200


def test_get_any_page__when_staff__then_response_is_never_cached(staff_client):
    response = staff_client.get(reverse("panel:dashboard"))

    assert "no-store" in response["Cache-Control"]
