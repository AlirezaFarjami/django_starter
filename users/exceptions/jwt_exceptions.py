from rest_framework import status
from rest_framework.exceptions import APIException


class JWTInvalidException(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "JWT is invalid or expired"
    default_code = "jwt_invalid_exception"
