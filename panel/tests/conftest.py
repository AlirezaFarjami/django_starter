import pytest
from model_bakery import baker


@pytest.fixture
def staff_client(client, db):
    staff = baker.make("users.User", is_staff=True)
    client.force_login(staff)
    return client


@pytest.fixture
def monitored_user(db):
    return baker.make("users.User", email="watched@example.com", phone=None)
