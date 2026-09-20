from typing import TYPE_CHECKING, cast

from django.contrib.auth import get_user_model
from django.db import transaction
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.generics import GenericAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from core.v1.schema import error_response, message_response
from users.services.google_auth_service import GoogleAuthService
from users.services.jwt_service import JWTService
from users.v1.serializers import GoogleLoginSerializer

if TYPE_CHECKING:
    from users.models import User as UserModel

User = get_user_model()


class GoogleLoginView(GenericAPIView):
    throttle_scope = "login"

    serializer_class = GoogleLoginSerializer

    @extend_schema(
        operation_id="auth_google",
        summary="Google Sign-In",
        description="Login/register with a Google **ID token** from the Google "
        "client SDK (not an access token). Matches by `google_id`, else links an "
        "existing account by verified email, else creates a new account. Sets "
        "`access_token` + `refresh_token` httpOnly cookies.",
        responses={
            200: message_response("Logged in; auth cookies set."),
            400: error_response("Google ID token invalid or expired."),
        },
    )
    def post(self, request: Request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        id_token = serializer.validated_data["id_token"]

        google_data = GoogleAuthService.verify_id_token(id_token)

        google_id: str = google_data["sub"]
        email: str | None = google_data.get("email")
        email_verified: bool = google_data.get("email_verified", False)

        with transaction.atomic():
            # Try login by google_id
            user = cast(
                "UserModel | None",
                User.objects.filter(google_id=google_id).first(),
            )

            # Link existing user by verified email
            if not user and email and email_verified:
                user = cast(
                    "UserModel | None",
                    User.objects.filter(email=email).first(),
                )
                if user and not user.google_id:
                    user.google_id = google_id
                    user.save(update_fields=["google_id"])

            # Create new user
            if not user:
                user = cast(
                    "UserModel",
                    User(
                        google_id=google_id,
                        email=email if email_verified else None,
                    ),
                )
                user.set_unusable_password()
                user.save()

            # Login (same pattern as OTP / password login)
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
