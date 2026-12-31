import logging

from djoser.conf import settings
from djoser.views import UserViewSet, action
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.response import Response
from rest_framework.serializers import Serializer

from core.v1.schema import error_response
from users.models import User
from users.services.identifier_service import Identifier
from users.services.notifier import Notifier
from users.services.otp_service import OTPService
from users.services.security_service import client_ip
from users.v1.serializers import (
    CustomUserSerializer,
    CustomUserUpdateSerializer,
    UpsertIdentifierSerializer,
)

logger = logging.getLogger(__name__)


@extend_schema_view(
    me=[
        extend_schema(
            methods=["GET"],
            operation_id="auth_me",
            summary="Read your profile",
            description="Return the current user's profile using the login cookie.",
            responses={
                200: CustomUserSerializer,
                401: error_response("Not authenticated."),
            },
        ),
        extend_schema(
            methods=["PATCH"],
            # Preserve the operation ID previously generated for API clients.
            operation_id="auth_me_2",
            summary="Change your username",
            description="Only username is editable here. Invalid values return "
            "field errors under `username`. To change an email or phone number, "
            "verify the new identifier through upsert-identifier/.",
            responses={
                200: CustomUserSerializer,
                401: error_response("Not authenticated."),
            },
        ),
    ],
    upsert_identifier=extend_schema(
        operation_id="auth_upsert_identifier",
        summary="Add / change email or phone",
        description="Sets an identifier on the account after OTP proof of "
        "ownership: first `POST /auth/otp/send/` with the **new** identifier, "
        "then call this with that identifier + received OTP. Notifies the "
        "user's other channel if set. Returns the updated profile.",
        responses={
            200: CustomUserSerializer,
            400: error_response("Invalid identifier, or OTP expired/invalid."),
            401: error_response("Not authenticated."),
        },
    ),
)
class CustomUserViewSet(UserViewSet):
    """
    Custom UserViewSet extending Djoser's UserViewSet.
    Registration is now handled via OTP verify (Step 1.3). This ViewSet
    provides me and upsert_identifier. Password change uses the OTP-gated
    flow or password-change/with-old-password/.
    """

    serializer_action_classes = {"upsert_identifier": UpsertIdentifierSerializer}

    def get_object(self) -> User:
        if getattr(self, "action", None) in ("me", "upsert_identifier"):
            return self.request.user  # type: ignore
        return super().get_object()

    def get_serializer_class(self):
        # djoser routes every `me` method through SERIALIZERS.current_user,
        # where email and phone are writable - fine for reading, wrong for a
        # PATCH the user sends themselves. Writes get the narrower serializer.
        if self.action == "me" and self.request.method in ("PUT", "PATCH"):
            return CustomUserUpdateSerializer

        serializer = self.serializer_action_classes.get(self.action)
        if serializer:
            return serializer
        return super().get_serializer_class()

    def get_user_update_serializer(self) -> type[Serializer]:
        return settings.SERIALIZERS.current_user

    @action(methods=["post"], detail=False)
    def upsert_identifier(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        identifier_text = serializer.validated_data.get("identifier")
        identifier = Identifier.from_text(identifier_text)
        otp = serializer.validated_data.get("otp")

        OTPService.verify_otp(identifier, otp, ip=client_ip(request))

        user = self.get_object()
        notify_user = Notifier.notify(identifier=identifier, user=user)

        update_data = {identifier.type.value: identifier.text}
        UpdateSerializer = self.get_user_update_serializer()
        update_serializer = UpdateSerializer(
            user, data=update_data, partial=True, context=self.get_serializer_context()
        )
        update_serializer.is_valid(raise_exception=True)
        self.perform_update(update_serializer)

        notify_user()

        return Response(update_serializer.data, status=status.HTTP_200_OK)
