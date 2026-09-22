from django.contrib.auth import get_user_model
from django.contrib.auth.models import update_last_login
from django.contrib.auth.password_validation import validate_password
from djoser.serializers import UserSerializer as BaseUserSerializer
from rest_framework import serializers

from users.services.identifier_service import Identifier


_IDENTIFIER_HELP = (
    "Email, or Iranian phone as `+98` + 10 digits (e.g. `+989123456789`)."
)


class SendOTPSerializer(serializers.Serializer):
    identifier = serializers.CharField(help_text=_IDENTIFIER_HELP)


class VerifyOTPSerializer(serializers.Serializer):
    identifier = serializers.CharField(help_text=_IDENTIFIER_HELP)
    otp = serializers.CharField(help_text="Code received via email/SMS.")


# The lockout counts wrong passwords, not malformed requests, so the view has
# to tell the two apart — this code is how it does that.
INVALID_CREDENTIALS_CODE = "invalid_credentials"


class PasswordLoginSerializer(serializers.Serializer):
    identifier = serializers.CharField(help_text=_IDENTIFIER_HELP)
    password = serializers.CharField(style={"input_type": "password"}, write_only=True)

    def validate(self, attrs: dict):
        identifier = Identifier.from_text(attrs["identifier"])
        User = get_user_model()
        user = User.objects.filter(**{identifier.type.value: identifier.text}).first()

        if not user or not user.check_password(attrs["password"]):
            raise serializers.ValidationError(
                "Invalid credentials", code=INVALID_CREDENTIALS_CODE
            )

        update_last_login(sender=User, user=user)
        attrs["user"] = user
        return attrs


class UpsertIdentifierSerializer(serializers.Serializer):
    identifier = serializers.CharField(
        help_text="The NEW email/phone to set. " + _IDENTIFIER_HELP
    )
    otp = serializers.CharField(help_text="Code sent to that new identifier.")


class PasswordChangeRequestOTPSerializer(serializers.Serializer):
    channel = serializers.ChoiceField(
        choices=["email", "phone"],
        help_text="Which of the user's own identifiers receives the OTP.",
    )


class PasswordChangeVerifyOTPSerializer(serializers.Serializer):
    otp = serializers.CharField()


class PasswordChangeCompleteSerializer(serializers.Serializer):
    new_password = serializers.CharField(
        style={"input_type": "password"},
        write_only=True,
    )

    def validate_new_password(self, value: str):
        from django.contrib.auth.password_validation import validate_password

        validate_password(value)
        return value


class CustomUserSerializer(BaseUserSerializer):
    class Meta(BaseUserSerializer.Meta):
        fields = BaseUserSerializer.Meta.fields + ("phone",)


class CustomUserUpdateSerializer(serializers.ModelSerializer):
    """Self-service profile edit, used by `PATCH /auth/me/`.

    Only `username` is writable. `email` and `phone` stay read-only here on
    purpose: they are proof-of-ownership fields and change only through
    `upsert_identifier`, which requires an OTP sent to the new identifier.
    Exposing them on a plain PATCH would hand an attacker with a stolen
    session a way around that check.

    The field list mirrors CustomUserSerializer so a client can keep using one
    user shape for both the read and the update response.
    """

    class Meta:
        model = get_user_model()
        fields = ("id", "email", "username", "phone")
        read_only_fields = ("id", "email", "phone")
        # The column is nullable (User.save fills a blank one with the user's
        # own UUID), so without this a blank PATCH would silently reset the
        # username to a UUID instead of failing.
        extra_kwargs = {
            "username": {
                "required": True,
                "allow_null": False,
                "allow_blank": False,
            },
        }


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_old_password(self, value: str) -> str:
        user = self.context["request"].user

        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect")

        return value

    def validate_new_password(self, value: str) -> str:
        validate_password(value)
        return value


class GoogleLoginSerializer(serializers.Serializer):
    id_token = serializers.CharField(
        help_text="Google **ID token** from the Google client SDK (not an access token)."
    )
