from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from core.v1.schema import error_response, message_response
from users.services.jwt_service import JWTService
from users.services.security_service import SecurityService, client_ip
from users.types import SecurityAlertType
from users.v1.serializers import INVALID_CREDENTIALS_CODE, PasswordLoginSerializer


def _is_wrong_password(error: ValidationError) -> bool:
    """A wrong password, as opposed to a request that never carried a full pair
    of credentials — a missing field is a client bug, and counting it would let
    anyone lock an account without guessing anything."""
    codes = error.get_codes()
    if not isinstance(codes, dict):
        return False
    return any(INVALID_CREDENTIALS_CODE in field for field in codes.values())


class PasswordLoginView(GenericAPIView):
    throttle_scope = "login"

    serializer_class = PasswordLoginSerializer

    @extend_schema(
        operation_id="auth_login",
        summary="Password login",
        description="Login with `identifier` (email or `+98…` phone) + password. "
        "Only for accounts that set a password; OTP-created accounts without one "
        "must use OTP or Google login. Sets `access_token` + `refresh_token` "
        "httpOnly cookies.",
        responses={
            200: message_response("Logged in; auth cookies set."),
            400: error_response("Invalid credentials."),
            429: error_response(
                "Throttled, or the identifier is locked after too many wrong "
                "passwords in a row."
            ),
        },
    )
    def post(self, request: Request):
        # Lockout is keyed on the raw identifier, so a wrong password for an
        # address that owns no account counts the same as one that does — the
        # response must not distinguish them.
        identifier = (
            request.data.get("identifier", "") if isinstance(request.data, dict) else ""
        )
        SecurityService.ensure_not_locked(SecurityAlertType.LOGIN_LOCKOUT, identifier)

        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except ValidationError as error:
            if _is_wrong_password(error):
                SecurityService.record_failure(
                    SecurityAlertType.LOGIN_LOCKOUT, identifier, client_ip(request)
                )
            raise

        SecurityService.clear_failures(SecurityAlertType.LOGIN_LOCKOUT, identifier)
        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)
        response = Response(
            {"message": "Login successful"},
            status=status.HTTP_200_OK,
        )
        JWTService.set_jwt_cookies(
            response,
            refresh=refresh,
            access=refresh.access_token,
        )
        return response


class TokenRefreshView(GenericAPIView):
    """
    Refresh access token using the refresh token from HTTP-only cookie (or body).
    Sets the new access token in an HTTP-only cookie; optionally rotates and
    sets a new refresh token cookie if SIMPLE_JWT ROTATE_REFRESH_TOKENS is True.
    """

    serializer_class = TokenRefreshSerializer
    permission_classes = ()
    authentication_classes = ()

    @extend_schema(
        operation_id="auth_refresh",
        summary="Refresh tokens",
        description="Call when a request returns 401, then retry it. Browsers: "
        "no body — the `refresh_token` httpOnly cookie is read automatically. "
        "Non-browser clients may send body `refresh` instead. Sets a fresh "
        "`access_token` cookie (and rotated `refresh_token` cookie); tokens are "
        "never returned in the body.",
        request=inline_serializer(
            name="TokenRefreshRequest",
            fields={
                "refresh": serializers.CharField(
                    required=False,
                    help_text="Only for non-browser clients; browsers rely on the cookie.",
                )
            },
        ),
        responses={
            200: message_response("New auth cookies set."),
            401: error_response(
                "Refresh token missing, invalid, or expired → re-login."
            ),
        },
    )
    def post(self, request: Request):
        refresh_token = request.COOKIES.get("refresh_token") or request.data.get(
            "refresh"
        )
        if not refresh_token:
            return Response(
                {"detail": "Refresh token required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        serializer = self.get_serializer(data={"refresh": refresh_token})
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError, InvalidToken:
            return Response(
                {"detail": "Token is invalid or expired"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        validated = serializer.validated_data
        access = validated["access"]
        refresh = validated.get("refresh", refresh_token)

        response = Response(
            {"message": "Token refreshed"},
            status=status.HTTP_200_OK,
        )
        JWTService.set_jwt_cookies(response, refresh=refresh, access=access)
        return response


class LogoutView(GenericAPIView):
    """Clear all auth cookies (access, refresh, forgot_password token)."""

    @extend_schema(
        operation_id="auth_logout",
        summary="Logout",
        description="Clears the `access_token`, `refresh_token` and "
        "`forgot_password_token` cookies. Succeeds even when unauthenticated.",
        request=None,
        responses={200: message_response("Auth cookies cleared.")},
    )
    def post(self, request: Request):
        response = Response(
            {"message": "Logged out successfully"},
            status=status.HTTP_200_OK,
        )
        JWTService.clear_auth_cookies(response)
        return response
