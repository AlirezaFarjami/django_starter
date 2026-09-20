from rest_framework import status
from rest_framework.exceptions import APIException


class OTPInvalidException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "OTP expired or invalid"
    default_code = "otp_invalid_exception"


class OTPAlreadySentException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "OTP already sent"
    default_code = "otp_already_sent_exception"
