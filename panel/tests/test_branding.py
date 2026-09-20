"""Brand assets live in the project static dir and are shared: a wrong path
here is a broken tab icon in dev and a 500 under prod's manifest storage."""

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db

ICON = "brand/icon.png"


def test_get_dashboard__when_rendered__then_links_the_brand_icon(staff_client):
    body = staff_client.get(reverse("panel:dashboard")).content.decode()

    assert ICON in body


def test_get_admin_index__when_rendered__then_links_the_brand_icon(staff_client):
    body = staff_client.get(reverse("admin:index")).content.decode()

    assert ICON in body
