"""Project-level middleware."""

from collections.abc import Callable

from django.http import HttpRequest, HttpResponse
from django.utils import timezone

from core.services.jalali import TEHRAN

# The staff-facing surfaces. Everything else is API traffic that must keep
# rendering UTC for the frontend.
OPERATOR_PATH_PREFIXES = ("/admin/", "/panel/")


class OperatorTimezoneMiddleware:
    """Run the staff surfaces on Tehran wall-clock time, leaving the API on UTC.

    `USE_TZ` is on with `TIME_ZONE` UTC, so without this the admin's "Now"
    shortcut, its "you are N hours ahead of server time" note, and its date
    filters ("Today", "Past 7 days") all work off UTC — which puts the last
    3.5 hours of every Tehran day in the wrong bucket. Storage is untouched:
    values are still saved in UTC.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.path.startswith(OPERATOR_PATH_PREFIXES):
            timezone.activate(TEHRAN)
        else:
            timezone.deactivate()
        return self.get_response(request)
