"""Read-side queries for the staff monitoring panel.

The panel watches the accounts and the auth surface — who signed up, how they
log in, which identifiers got locked out. Domain apps added on top of this
starter bring their own selectors and their own pages.
"""

import uuid
from datetime import timedelta

from django.db.models import Q, QuerySet
from django.shortcuts import get_object_or_404
from django.utils import timezone

from users.models import SecurityAlert, User


def _as_id(query: str) -> uuid.UUID | None:
    """Parse a search box entry as an id, or None if it isn't one. Filtering on a
    non-UUID string would make the DB error on the cast."""
    try:
        return uuid.UUID(query)
    except ValueError:
        return None


def user_monitor_list(*, query: str | None = None) -> QuerySet:
    """All users, newest first. `query` matches email/phone (partial) or an
    exact id."""
    users = User.objects.all().order_by("-date_joined")
    if query:
        match = Q(email__icontains=query) | Q(phone__icontains=query)
        searched_id = _as_id(query)
        if searched_id is not None:
            match |= Q(id=searched_id)
        users = users.filter(match)
    return users


def get_monitored_user(pk: uuid.UUID) -> User:
    return get_object_or_404(User.objects.all(), pk=pk)


def security_alert_list() -> QuerySet:
    """Auth lockouts, newest first (the model's own ordering)."""
    return SecurityAlert.objects.all()


def overview_stats() -> dict:
    """Dashboard numbers: account totals, sign-in methods, and a 7-day pulse.
    One dict so the view stays a pass-through."""
    week_ago = timezone.now() - timedelta(days=7)
    return {
        "users_total": User.objects.count(),
        "users_joined_last_7d": User.objects.filter(date_joined__gte=week_ago).count(),
        "users_active": User.objects.filter(is_active=True).count(),
        "users_staff": User.objects.filter(is_staff=True).count(),
        "users_with_google": User.objects.exclude(google_id=None).count(),
        "alerts_total": SecurityAlert.objects.count(),
        "alerts_last_7d": SecurityAlert.objects.filter(
            created_at__gte=week_ago
        ).count(),
    }
