import datetime as dt

import jwt
from django.conf import settings

from config.constants import (
    JWT_SECRET_KEY,
    PASSWORD_RESET_TOKEN_COOKIE_NAME,
    TEMP_TOKEN_TTL_SECONDS,
)
from users.exceptions.jwt_exceptions import JWTInvalidException


class JWTService:
    @classmethod
    def _generate_token(cls, data: dict):
        return jwt.encode(data, JWT_SECRET_KEY, algorithm="HS256")

    @classmethod
    def _decode_token(cls, token: str) -> dict:
        try:
            return jwt.decode(token, JWT_SECRET_KEY, algorithms=["HS256"])
        except jwt.InvalidTokenError as e:
            raise JWTInvalidException() from e

    @classmethod
    def get_password_reset_temp_token(cls, user) -> str:
        """
        Generate a short-lived JWT that can only be used for password change.

        The token:
        - is scoped via `scope="password_change_only"`
        - is tied to the user via `sub=user.id`
        - uses `TEMP_TOKEN_TTL_SECONDS` for expiry
        """
        exp = dt.datetime.now(dt.UTC) + dt.timedelta(seconds=TEMP_TOKEN_TTL_SECONDS)
        data = {
            "sub": str(user.id),
            "scope": "password_change_only",
            "exp": exp,
        }
        return cls._generate_token(data)

    @classmethod
    def validate_password_reset_temp_token(cls, token: str) -> dict:
        """
        Decode and validate a password-change temp token.

        - Ensures the token is valid and not expired
        - Ensures `scope` is `password_change_only`

        Returns the decoded payload on success, raises `JWTInvalidException` otherwise.
        """
        data = cls._decode_token(token)
        scope = data.get("scope")
        if scope != "password_change_only":
            raise JWTInvalidException()
        return data

    @classmethod
    def set_jwt_cookies(cls, response, refresh, access=None):
        secure = not settings.DEBUG
        response.set_cookie(
            key="refresh_token",
            value=str(refresh),
            httponly=True,
            secure=secure,
            samesite="Lax",
            max_age=60 * 60 * 24 * 365,  # 1 year
        )

        if access:
            response.set_cookie(
                key="access_token",
                value=str(access),
                httponly=True,
                secure=secure,
                samesite="Lax",
                max_age=60 * 60 * 24,  # 1 day
            )

        return response

    @classmethod
    def set_password_change_temp_cookie(cls, response, token: str):
        """Set the password-change temp token in an HTTP-only cookie."""
        secure = not settings.DEBUG
        response.set_cookie(
            key=PASSWORD_RESET_TOKEN_COOKIE_NAME,
            value=token,
            httponly=True,
            secure=secure,
            samesite="Lax",
            max_age=TEMP_TOKEN_TTL_SECONDS,
        )
        return response

    @classmethod
    def clear_password_change_temp_cookie(cls, response):
        """Clear the password-change temp token cookie."""
        response.delete_cookie(
            PASSWORD_RESET_TOKEN_COOKIE_NAME, path="/", samesite="Lax"
        )
        return response

    @classmethod
    def clear_auth_cookies(cls, response):
        """Clear auth cookies (access, refresh, forgot-password temp token)."""
        response.delete_cookie("access_token", path="/", samesite="Lax")
        response.delete_cookie("refresh_token", path="/", samesite="Lax")
        response.delete_cookie(
            PASSWORD_RESET_TOKEN_COOKIE_NAME, path="/", samesite="Lax"
        )

        return response
