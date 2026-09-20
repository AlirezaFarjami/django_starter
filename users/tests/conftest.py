import pytest
from django.core.cache import cache
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture(autouse=True)
def clear_cache():
    """OTPs, lockout counters and throttle history all live in the cache, and
    the locmem backend keeps it for the whole test process — clear it so one
    test can't throttle or lock out the next."""
    cache.clear()
    yield
    cache.clear()
