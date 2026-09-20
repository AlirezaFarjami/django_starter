from rest_framework import status
from rest_framework.exceptions import APIException


class TooManyAttemptsException(APIException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = "Too many failed attempts. Try again later."
    default_code = "too_many_attempts_exception"
