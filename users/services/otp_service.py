import secrets
import string

from django.core.cache import cache

from config import constants
from users.exceptions.otp_exceptions import OTPAlreadySentException, OTPInvalidException
from users.services.identifier_service import Identifier
from users.services.security_service import SecurityService
from users.types import SecurityAlertType


class OTPService:
    @classmethod
    def _generate_otp(cls, length: int = constants.OTP_CODE_LENGTH) -> str:
        return "".join(secrets.choice(string.digits) for _ in range(length))

    @classmethod
    def _store_otp(cls, identifier: Identifier, otp: str):
        cache.set(
            key=f"otp:{identifier.text}",
            value=otp,
            timeout=constants.OTP_TTL_SECONDS,
        )

    @classmethod
    def _get_stored_otp(cls, identifier: Identifier):
        return cache.get(f"otp:{identifier.text}")

    @classmethod
    def _delete_otp(cls, identifier: Identifier):
        cache.delete(f"otp:{identifier.text}")

    @classmethod
    def _can_send_otp(cls, identifier: Identifier):
        stored_otp = cls._get_stored_otp(identifier)
        return not stored_otp

    @classmethod
    def send_otp(cls, identifier: Identifier):
        # A locked identifier cannot verify anything, so sending it a code only
        # spends money and spams whoever actually owns the address.
        SecurityService.ensure_not_locked(
            SecurityAlertType.OTP_LOCKOUT, identifier.text
        )

        if not cls._can_send_otp(identifier):
            raise OTPAlreadySentException()
        otp = cls._generate_otp()
        otp_sender = identifier.otp_sender
        otp_sender.send_otp(identifier=identifier, otp=otp)
        cls._store_otp(identifier, otp)

    @classmethod
    def verify_otp(cls, identifier: Identifier, otp: str, ip: str | None = None):
        """Guarded by SecurityService: too many wrong codes in a row lock this
        identifier out of every OTP flow (login, register, password change)
        until the lock expires."""
        SecurityService.ensure_not_locked(
            SecurityAlertType.OTP_LOCKOUT, identifier.text
        )

        stored_otp = cls._get_stored_otp(identifier)
        if otp != stored_otp:
            # Only a wrong code sent while a real one is live counts as a guess.
            # With no code stored there is nothing to guess at, and the common
            # case is honest: an SMS that arrived after its two minutes, or a
            # code already spent.
            if stored_otp is not None:
                SecurityService.record_failure(
                    SecurityAlertType.OTP_LOCKOUT, identifier.text, ip
                )
            raise OTPInvalidException()

        SecurityService.clear_failures(SecurityAlertType.OTP_LOCKOUT, identifier.text)
        cls._delete_otp(identifier)
