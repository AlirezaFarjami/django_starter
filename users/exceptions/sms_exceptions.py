from rest_framework import status
from rest_framework.exceptions import APIException


class SMSSendException(APIException):
    """Report unavailable SMS delivery without exposing provider details."""

    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "SMS send failed"
    default_code = "sms_send_exception"
