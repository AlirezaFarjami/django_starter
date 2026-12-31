from functools import partial

from core.services.logger import Logger
from core.services.translator import translator as _
from users.exceptions.sms_exceptions import SMSSendException
from users.models import User
from users.services.email_service import EmailService
from users.services.identifier_service import Identifier, IdentifierType
from users.services.sms_service import SMSService

logger = Logger(__name__)


class Notifier:
    @classmethod
    def _sms(cls, phone: str, new_identifier: str, identifier_type: str) -> None:
        # The account has already changed. A failed notification must not
        # report the update itself as failed.
        try:
            SMSService.send_identifier_changed_message(
                phone=phone,
                identifier_type=identifier_type,
                new_identifier=new_identifier,
            )
        except SMSSendException:
            logger.error("Could not deliver identifier change notification")

    @classmethod
    def unable_to_notify(cls):
        logger.error("Unable to notify user")

    @classmethod
    def notify(cls, identifier: Identifier, user: User):
        """Capture the old contact before the user is updated."""
        if user.phone and (identifier.type == IdentifierType.PHONE or not user.email):
            return partial(
                cls._sms,
                phone=user.phone,
                new_identifier=identifier.text,
                identifier_type=identifier.type.value,
            )
        if user.email:
            return partial(
                EmailService.send_identifier_changed_email,
                username=user.username,
                email=user.email,
                new_identifier=identifier.text,
                identifier_type=_(identifier.type.value),
            )
        return cls.unable_to_notify
