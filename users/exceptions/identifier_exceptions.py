from rest_framework import status
from rest_framework.exceptions import APIException


class InvalidIdentifierException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid identifier"
    default_code = "identifier_exception"
