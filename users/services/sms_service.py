import httpx
from pydantic import BaseModel

from config import constants
from core.services.logger import Logger
from users.exceptions.sms_exceptions import SMS_IR_STATUS_MESSAGES, SMSSendException

logger = Logger(__name__)


class VerifyPayload(BaseModel):
    mobile: str
    templateId: int
    parameters: list[dict]


class SMSService:
    @classmethod
    def send_with_pattern(cls, payload: dict) -> bool:
        try:
            response = httpx.post(
                url=constants.SMS_IR_VERIFY_URL,
                headers=constants.SMS_IR_HEADERS,
                json=payload,
            )
        except httpx.ReadTimeout as e:
            logger.error(f"SMS send failed: {e}")
            raise SMSSendException() from None
        except httpx.ConnectError as e:
            logger.error(f"SMS send failed: {e}")
            raise SMSSendException() from None

        response_json = response.json()
        if response_json.get("status", 0) != 1:
            status = SMS_IR_STATUS_MESSAGES[response_json.get("status", 0)]
            logger.error(f"SMS send failed: {status}")
            raise SMSSendException()
        return True

    @classmethod
    def send_otp_message(cls, phone: str, otp: str) -> bool:
        payload = VerifyPayload(
            mobile=phone,
            templateId=constants.SMS_IR_OTP_TEMPLATE_ID,
            parameters=[{"name": "CODE", "value": otp}],
        )
        return cls.send_with_pattern(payload.model_dump())

    @classmethod
    def send_identifier_changed_message(
        cls, phone: str, identifier_type: str, new_identifier: str
    ) -> bool:
        payload = VerifyPayload(
            mobile=phone,
            templateId=constants.SMS_IR_IDENTIFIER_CHANGED_TEMPLATE_ID,
            parameters=[
                {"name": "TYPE", "value": identifier_type},
                {"name": "VALUE", "value": new_identifier},
            ],
        )
        return cls.send_with_pattern(payload.model_dump())
