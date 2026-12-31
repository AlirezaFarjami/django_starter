from abc import ABC, abstractmethod

from users.services.email_service import EmailService
from users.services.sms_service import SMSService


class OTPSender(ABC):
    @classmethod
    @abstractmethod
    def send_otp(cls, identifier, otp: str):
        raise NotImplementedError()


class SMSSender(OTPSender):
    @classmethod
    def send_otp(cls, identifier, otp: str):
        SMSService.send_otp_message(phone=identifier.text, otp=otp)


class EmailSender(OTPSender):
    @classmethod
    def send_otp(cls, identifier, otp: str):
        EmailService.send_otp_email(email=identifier.text, otp=otp)
