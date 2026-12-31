from django.contrib.auth import get_user_model
from django.db import transaction
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken

from core.v1.schema import error_response, message_response
from users.services.identifier_service import Identifier
from users.services.jwt_service import JWTService
from users.services.otp_service import OTPService
from users.services.security_service import client_ip
from users.services.throttle_service import OTPGlobalDailyThrottle
from users.v1.serializers import SendOTPSerializer, VerifyOTPSerializer

User = get_user_model()


class SendOTPView(GenericAPIView):
    # Adds the global SMS ceiling to the defaults; the anon/user daily caps
    # are dropped here because otp_global is the cap that matters for spend.
    throttle_classes = [ScopedRateThrottle, OTPGlobalDailyThrottle]
    throttle_scope = "otp_send"

    serializer_class = SendOTPSerializer

    @extend_schema(
        operation_id="auth_otp_send",
        summary="Send login OTP",
        description="Step 1 of OTP login/register. Sends a one-time code to "
        "`identifier` (email or `+98…` phone). Then call `POST /auth/otp/verify/`.",
        examples=[
            OpenApiExample(
                "Email", value={"identifier": "user@example.com"}, request_only=True
            ),
            OpenApiExample(
                "Phone", value={"identifier": "+989123456789"}, request_only=True
            ),
        ],
        responses={
            200: message_response("OTP sent."),
            400: error_response(
                "Invalid identifier format, or an OTP was already sent and is "
                "still valid (wait before retrying)."
            ),
            429: error_response("Throttled: per-IP rate, or global daily cap."),
            503: error_response("SMS delivery unavailable."),
        },
    )
    def post(self, request: Request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier_text = serializer.validated_data.get("identifier")
        identifier = Identifier.from_text(identifier_text)

        OTPService.send_otp(identifier)

        return Response({"message": "OTP sent"}, status=status.HTTP_200_OK)


class VerifyOTPView(GenericAPIView):
    throttle_scope = "otp_verify"

    serializer_class = VerifyOTPSerializer

    @extend_schema(
        operation_id="auth_otp_verify",
        summary="Verify OTP → login / register",
        description="Step 2 of OTP login. Auto-creates the account on first "
        "login (no separate register endpoint). On success sets `access_token` "
        "+ `refresh_token` httpOnly cookies — no tokens in the body; send all "
        "later requests with `credentials: 'include'`.",
        responses={
            200: message_response("Logged in; auth cookies set."),
            400: error_response("OTP expired/invalid, or invalid identifier."),
            429: error_response(
                "Throttled, or the identifier is locked after too many wrong "
                "codes in a row — wait and start over with a new OTP."
            ),
        },
    )
    def post(self, request: Request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        identifier_text = serializer.validated_data.get("identifier")
        identifier = Identifier.from_text(identifier_text)
        otp = serializer.validated_data.get("otp")

        OTPService.verify_otp(identifier, otp, ip=client_ip(request))

        with transaction.atomic():
            user = User.objects.filter(
                **{identifier.type.value: identifier.text}
            ).first()

            # New user → auto-create account with identifier, no password
            if not user:
                user = User(**{identifier.type.value: identifier.text})
                user.set_unusable_password()
                user.save()

            # Existing or newly created user → login and set cookies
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
