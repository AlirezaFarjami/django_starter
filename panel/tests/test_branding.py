"""Brand assets live in the project static dir and are shared: a wrong path
here is a broken tab icon in dev and a 500 under prod's manifest storage."""

import pytest
from django.urls import reverse

from config.constants import PROJECT_NAME

pytestmark = pytest.mark.django_db

ICON = "brand/icon.png"


def test_get_dashboard__when_rendered__then_links_the_brand_icon(staff_client):
    body = staff_client.get(reverse("panel:dashboard")).content.decode()

    assert ICON in body


def test_get_admin_index__when_rendered__then_links_the_brand_icon(staff_client):
    body = staff_client.get(reverse("admin:index")).content.decode()

    assert ICON in body


@pytest.mark.parametrize(
    ("page", "section"),
    [
        ("panel:dashboard", "panel:dashboard"),
        ("panel:user-list", "panel:user-list"),
        ("panel:user-detail", "panel:user-list"),
        ("panel:alert-list", "panel:alert-list"),
    ],
)
def test_get_panel__when_staff__then_shows_project_and_current_section(
    staff_client, monitored_user, page, section
):
    args = [monitored_user.pk] if page == "panel:user-detail" else []
    body = staff_client.get(reverse(page, args=args)).content.decode()

    assert PROJECT_NAME in body
    assert 'class="panel-sidebar"' in body
    assert f'href="{reverse(section)}" aria-current=' in body
    assert f'href="{reverse("admin:index")}"' in body
    assert f'action="{reverse("panel:user-list")}"' in body
