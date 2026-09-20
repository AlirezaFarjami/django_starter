import builtins
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import ClassVar

from config import constants
from users.exceptions.identifier_exceptions import InvalidIdentifierException
from users.services.otp_sender import EmailSender, OTPSender, SMSSender


class IdentifierType(Enum):
    EMAIL = "email"
    PHONE = "phone"


@dataclass()
class Identifier(ABC):
    text: str
    # `builtins.type`, not `type`: since Python 3.14 (PEP 649) class annotations
    # are evaluated lazily in a scope that sees class-level names, where the
    # `type` property below shadows the builtin.
    otp_sender: ClassVar[builtins.type[OTPSender]]
    _IDENTIFIER_PATTERNS: ClassVar[list[tuple[str, "builtins.type[Identifier]"]]] = []

    @classmethod
    @abstractmethod
    def _create(cls, text: str) -> "Identifier":
        raise NotImplementedError()

    @classmethod
    def from_text(cls, text: str) -> "Identifier":
        for pattern, identifier_type in cls._IDENTIFIER_PATTERNS:
            if re.match(pattern, text):
                return identifier_type._create(text)
        raise InvalidIdentifierException()

    @property
    @abstractmethod
    def type(self) -> IdentifierType:
        raise NotImplementedError()


@dataclass()
class EmailIdentifier(Identifier):
    otp_sender = EmailSender

    @classmethod
    def _create(cls, text: str) -> "Identifier":
        return cls(text=text)

    @property
    def type(self) -> IdentifierType:
        return IdentifierType.EMAIL


@dataclass()
class PhoneIdentifier(Identifier):
    otp_sender = SMSSender

    @classmethod
    def _create(cls, text: str) -> "Identifier":
        return cls(text=text.strip().lower())

    @property
    def type(self) -> IdentifierType:
        return IdentifierType.PHONE


Identifier._IDENTIFIER_PATTERNS = [
    (constants.EMAIL_REGEX, EmailIdentifier),
    (constants.PHONE_REGEX, PhoneIdentifier),
]
