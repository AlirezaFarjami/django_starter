from copy import deepcopy
from functools import partial

from core.services.logger import Logger
from core.services.translator import translator as _
from users.models import User
from users.services.email_service import EmailService
from users.services.identifier_service import Identifier, IdentifierType

logger = Logger(__name__)


class Notifier:
    @classmethod
    def _email(
        cls, username: str, email: str, new_identifier: str, identifier_type: str
    ) -> None:
        EmailService.send_identifier_changed_email(
            username=username,
            email=email,
            identifier_type=identifier_type,
            new_identifier=new_identifier,
        )
        print(
            f"""
            Dear user {email},
            your {identifier_type} has been changed to {new_identifier}
            """
        )

    @classmethod
    def _sms(
        cls, username: str, phone: str, new_identifier: str, identifier_type: str
    ) -> None:
        print(
            f"""
            Dear user {phone},
            your {identifier_type} has been changed to {new_identifier}
            """
        )

    @classmethod
    def unable_to_notify(cls):
        logger.error("Unable to notify user")

    @classmethod
    def notify(cls, identifier: Identifier, user: User):
        clone_user = deepcopy(user)
        if identifier.type == IdentifierType.PHONE and clone_user.phone:
            return partial(
                cls._sms,
                username=clone_user.username,
                phone=clone_user.phone,
                new_identifier=identifier.text,
                identifier_type=_("phone"),
            )
        if identifier.type == IdentifierType.EMAIL and clone_user.email:
            return partial(
                cls._email,
                username=clone_user.username,
                email=clone_user.email,
                new_identifier=identifier.text,
                identifier_type=_("email"),
            )
        if (
            identifier.type == IdentifierType.EMAIL
            and not clone_user.email
            and clone_user.phone
        ):
            return partial(
                cls._sms,
                username=clone_user.username,
                phone=clone_user.phone,
                new_identifier=identifier.text,
                identifier_type=_("email"),
            )
        if (
            identifier.type == IdentifierType.PHONE
            and not clone_user.phone
            and clone_user.email
        ):
            return partial(
                cls._email,
                username=clone_user.username,
                email=clone_user.email,
                new_identifier=identifier.text,
                identifier_type=_("phone"),
            )
        return partial(cls.unable_to_notify)
