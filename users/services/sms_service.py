import logging

from django.conf import settings
from django.utils.module_loading import import_string

from users.exceptions.sms_exceptions import SMSSendException

logger = logging.getLogger(__name__)


class SMSService:
    @staticmethod
    def _send(phone: str, event: str, **variables: str) -> bool:
        """Only an explicit acceptance by the backend permits caching an OTP."""
        if not settings.SMS_BACKEND:
            raise SMSSendException()
        try:
            send = import_string(settings.SMS_BACKEND)
            accepted = send(phone=phone, event=event, variables=variables)
        except Exception as exc:
            # Provider errors can contain credentials, phone numbers or OTPs.
            logger.error("SMS backend failed for %s (%s)", event, type(exc).__name__)
            raise SMSSendException() from None
        if accepted is not True:
            raise SMSSendException()
        return True

    @classmethod
    def send_otp_message(cls, phone: str, otp: str) -> bool:
        return cls._send(phone, "otp", code=otp)

    @classmethod
    def send_identifier_changed_message(
        cls, phone: str, identifier_type: str, new_identifier: str
    ) -> bool:
        return cls._send(
            phone,
            "identifier_changed",
            identifier_type=identifier_type,
            new_identifier=new_identifier,
        )
