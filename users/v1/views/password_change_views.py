from typing import cast

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from config.constants import OTP_TTL_SECONDS
from core.v1.schema import error_response, message_response
from users.services.identifier_service import Identifier
from users.services.jwt_service import JWTService
from users.services.otp_service import OTPService
from users.services.security_service import client_ip
from users.services.throttle_service import OTPGlobalDailyThrottle
from users.types import AuthenticatedUser
from users.v1.permissions import HasPasswordChangeToken
from users.v1.serializers import (
    PasswordChangeCompleteSerializer,
    PasswordChangeRequestOTPSerializer,
    PasswordChangeSerializer,
    PasswordChangeVerifyOTPSerializer,
)

User = get_user_model()
_PASSWORD_CHANGE_IDENTIFIER_CACHE_KEY = "password_change_identifier:{user_id}"


class PasswordChangeRequestOTPView(GenericAPIView):
    """Request OTP to be sent to the user's email or phone (requires auth)."""

    permission_classes = [IsAuthenticated]
    throttle_classes = [ScopedRateThrottle, OTPGlobalDailyThrottle]
    throttle_scope = "otp_send"
    serializer_class = PasswordChangeRequestOTPSerializer

    @extend_schema(
        operation_id="auth_password_change_request_otp",
        summary="Password change 1/3 — request OTP",
        description="OTP-gated flow; covers both *set first password* and "
        "*forgot password* (no old password needed, but user must be logged "
        "in). Sends OTP to the user's own `channel` (`email` | `phone`); that "
        f"channel must be set on the account. OTP valid for {OTP_TTL_SECONDS} seconds.",
        responses={
            200: message_response("OTP sent."),
            400: error_response("User has no email/phone set, or OTP already sent."),
            401: error_response("Not authenticated."),
            429: error_response("Throttled."),
            503: error_response("SMS delivery unavailable."),
        },
    )
    def post(self, request: Request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user: AuthenticatedUser = cast(AuthenticatedUser, request.user)
        channel = serializer.validated_data["channel"]

        identifier_text = getattr(user, channel)

        if not identifier_text:
            return Response(
                {"detail": f"User has no {channel} set."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        identifier = Identifier.from_text(identifier_text)
        OTPService.send_otp(identifier)

        cache.set(
            key=_PASSWORD_CHANGE_IDENTIFIER_CACHE_KEY.format(user_id=user.id),
            value=identifier_text,
            timeout=OTP_TTL_SECONDS,
        )

        return Response({"message": "OTP sent"}, status=status.HTTP_200_OK)


class PasswordChangeVerifyOTPView(GenericAPIView):
    """Verify OTP and set password-change temp token in cookie (requires auth)."""

    permission_classes = [IsAuthenticated]
    serializer_class = PasswordChangeVerifyOTPSerializer

    @extend_schema(
        operation_id="auth_password_change_verify_otp",
        summary="Password change 2/3 — verify OTP",
        description="Verifies the OTP from step 1. Sets the short-lived "
        "`forgot_password_token` httpOnly cookie (~10 min) that the complete "
        "step requires.",
        responses={
            200: message_response("OTP verified; temp cookie set."),
            400: error_response(
                "OTP invalid/expired, or step 1 expired — restart the flow."
            ),
            401: error_response("Not authenticated."),
        },
    )
    def post(self, request: Request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = cast(AuthenticatedUser, request.user)
        otp = serializer.validated_data["otp"]

        identifier_text = cache.get(
            key=_PASSWORD_CHANGE_IDENTIFIER_CACHE_KEY.format(user_id=user.id)
        )
        if not identifier_text:
            return Response(
                {
                    "detail": "OTP request expired or not found.\
                        Please request a new OTP."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        identifier = Identifier.from_text(identifier_text)
        OTPService.verify_otp(identifier, otp, ip=client_ip(request))

        cache.delete(key=_PASSWORD_CHANGE_IDENTIFIER_CACHE_KEY.format(user_id=user.id))

        temp_token = JWTService.get_password_reset_temp_token(user)
        response = Response(
            {"message": "OTP verified. You can now complete password change."},
            status=status.HTTP_200_OK,
        )
        JWTService.set_password_change_temp_cookie(response, temp_token)

        return response


class PasswordChangeCompleteView(GenericAPIView):
    """Complete password change (requires auth + valid password-change temp token)."""

    permission_classes = [IsAuthenticated, HasPasswordChangeToken]
    serializer_class = PasswordChangeCompleteSerializer

    @extend_schema(
        operation_id="auth_password_change_complete",
        summary="Password change 3/3 — complete",
        description="Sets `new_password` (Django validators apply). Requires "
        "the `forgot_password_token` cookie from step 2. Revokes every "
        "existing session's tokens, clears the temp cookie, sets fresh auth "
        "cookies — other devices get logged out.",
        responses={
            200: message_response("Password changed; fresh auth cookies set."),
            400: error_response("New password fails validators."),
            403: error_response("Missing/expired `forgot_password_token` cookie."),
        },
    )
    def post(self, request: Request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user: User = cast(User, request.user)
        new_password = serializer.validated_data["new_password"]

        with transaction.atomic():
            user.set_password(new_password)
            user.save(update_fields=["password"])

            # Revoke all existing tokens for this user (access + refresh) for security.
            for token in OutstandingToken.objects.filter(user=user):
                BlacklistedToken.objects.get_or_create(token=token)

            refresh = RefreshToken.for_user(user)

        response = Response(
            {"message": "Password changed successfully"},
            status=status.HTTP_200_OK,
        )
        JWTService.clear_password_change_temp_cookie(response)
        JWTService.set_jwt_cookies(
            response,
            refresh=refresh,
            access=refresh.access_token,
        )

        return response


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        operation_id="auth_password_change_with_old_password",
        summary="Password change — with old password",
        description="One-step alternative to the OTP flow for users who know "
        "their current password. Revokes every existing session's tokens and "
        "sets fresh auth cookies.",
        request=PasswordChangeSerializer,
        responses={
            200: message_response("Password changed; fresh auth cookies set."),
            400: error_response(
                "Old password incorrect, or new password fails validators."
            ),
            401: error_response("Not authenticated."),
        },
    )
    def post(self, request):
        serializer = PasswordChangeSerializer(
            data=request.data,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)

        user: User = cast(User, request.user)
        new_password = serializer.validated_data["new_password"]

        with transaction.atomic():
            user.set_password(new_password)
            user.save(update_fields=["password"])

            # Revoke all existing tokens for this user (access + refresh) for security.
            for token in OutstandingToken.objects.filter(user=user):
                BlacklistedToken.objects.get_or_create(token=token)

            refresh = RefreshToken.for_user(user)

        response = Response(
            {"message": "Password changed successfully"},
            status=status.HTTP_200_OK,
        )
        JWTService.set_jwt_cookies(
            response,
            refresh=refresh,
            access=refresh.access_token,
        )

        return response
