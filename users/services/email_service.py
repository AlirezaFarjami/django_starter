import logging

from django.core.mail import EmailMessage
from django.template.loader import render_to_string

from config.constants import MAIL_FROM, PROJECT_NAME

logger = logging.getLogger(__name__)


class EmailService:
    @classmethod
    def send_email(
        cls, recpient_email_address: str, template: str, context: dict
    ) -> None:
        body = render_to_string(template, context or {})

        email_message = EmailMessage(
            subject=context.get("subject") or "Notification",
            body=body,
            from_email=MAIL_FROM,
            to=[recpient_email_address],
        )

        if template.lower().endswith((".html", ".htm")):
            email_message.content_subtype = "html"

        try:
            email_message.send(fail_silently=True)
            logger.info(
                f"Email sent successfully to {recpient_email_address} "
                f"with subject: {context.get('subject', 'Notification')}"
            )
        except Exception as e:
            logger.error(f"Failed to send email to {recpient_email_address}: {str(e)}")

    @classmethod
    def send_otp_email(cls, email: str, otp: str) -> None:
        cls.send_email(
            recpient_email_address=email,
            template="email/otp.html",
            context={
                "otp": otp,
                "subject": f"کد تایید - {PROJECT_NAME}",
                "site_name": PROJECT_NAME,
            },
        )

    @classmethod
    def send_identifier_changed_email(
        cls, username: str, email: str, identifier_type: str, new_identifier: str
    ) -> None:
        cls.send_email(
            recpient_email_address=email,
            template="email/identifier_changed.html",
            context={
                "username": username,
                "identifier_type": identifier_type,
                "new_identifier": new_identifier,
                "subject": f"توجه - اطلاعیه تغییر شناسه - {PROJECT_NAME}",
                "site_name": PROJECT_NAME,
            },
        )
