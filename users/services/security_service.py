"""Brute-force lockout for the credential endpoints.

Both auth entry points share one mechanism — OTP verify (login/register) and
password login — keyed by the identifier as typed, not by user, so guessing
against an account that does not exist yet counts the same.

Counters live in the cache (Redis in prod), so a guessing run costs no writes;
only the lockout itself is persisted, as a SecurityAlert staff read in the
panel. Rate throttles (DRF, per IP) sit in front of this and cap request
volume; the lockout is what protects a single account from a slow drip.
"""

import ipaddress

from django.core.cache import cache
from rest_framework.request import Request

from config import constants
from core.services.logger import Logger
from users.exceptions.security_exceptions import TooManyAttemptsException
from users.models import SecurityAlert
from users.types import SecurityAlertType

logger = Logger(__name__)

# Identifiers are attacker-supplied; cap them before they reach a cache key or
# the alert column.
_MAX_IDENTIFIER_LENGTH = 150


def client_ip(request: Request) -> str | None:
    """Caller's IP, preferring the first X-Forwarded-For hop (prod runs behind a
    proxy). Spoofable by design — it is a lead for staff, never something we
    lock on.

    The header is attacker-controlled and the column it feeds is Postgres
    `inet`, which rejects anything that is not an address — so anything
    unparseable becomes None rather than a 500 on the request that trips the
    lock.
    """
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    candidate = (
        forwarded.split(",")[0] if forwarded else request.META.get("REMOTE_ADDR")
    )
    return _parse_ip(candidate)


def _parse_ip(value: str | None) -> str | None:
    try:
        return str(ipaddress.ip_address((value or "").strip()))
    except ValueError:
        return None


class SecurityService:
    @classmethod
    def ensure_not_locked(cls, alert_type: SecurityAlertType, identifier: str) -> None:
        if cache.get(cls._lock_key(alert_type, identifier)):
            raise TooManyAttemptsException()

    @classmethod
    def record_failure(
        cls,
        alert_type: SecurityAlertType,
        identifier: str,
        ip: str | None = None,
    ) -> None:
        """Count one wrong code/password; the last allowed one locks the
        identifier and raises the alert.

        Deliberately silent: the caller still returns its own "invalid" error,
        so the response never tells an attacker which attempt was the last.
        """
        key = cls._failure_key(alert_type, identifier)
        # add-then-incr, not get-then-set: incr is atomic on Redis, so parallel
        # guesses against one identifier can't all read the same count and slip
        # past the cap together. add() only seeds the counter (and its TTL) when
        # no one else has.
        cache.add(key, 0, timeout=constants.LOCKOUT_SECONDS)
        try:
            failures = cache.incr(key)
        except ValueError:
            # The counter expired between the add and the incr; this attempt is
            # the first of a new window.
            cache.set(key, 1, timeout=constants.LOCKOUT_SECONDS)
            failures = 1

        if failures < constants.MAX_FAILED_ATTEMPTS:
            return

        cache.delete(key)
        cache.set(
            cls._lock_key(alert_type, identifier),
            True,
            timeout=constants.LOCKOUT_SECONDS,
        )
        SecurityAlert.objects.create(
            type=alert_type,
            identifier=cls._normalize(identifier),
            ip_address=ip,
        )
        logger.warning(f"{alert_type}: locked '{cls._normalize(identifier)}' ip={ip}")

    @classmethod
    def clear_failures(cls, alert_type: SecurityAlertType, identifier: str) -> None:
        """Called after a success, so scattered mistakes never add up to a
        lockout — only failures in a row do."""
        cache.delete(cls._failure_key(alert_type, identifier))

    @classmethod
    def _failure_key(cls, alert_type: SecurityAlertType, identifier: str) -> str:
        return f"security:fail:{alert_type}:{cls._normalize(identifier)}"

    @classmethod
    def _lock_key(cls, alert_type: SecurityAlertType, identifier: str) -> str:
        return f"security:lock:{alert_type}:{cls._normalize(identifier)}"

    @staticmethod
    def _normalize(identifier: str | None) -> str:
        return str(identifier or "").strip()[:_MAX_IDENTIFIER_LENGTH]
