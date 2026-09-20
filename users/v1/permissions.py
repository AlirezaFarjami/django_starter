from rest_framework.permissions import BasePermission

from config.constants import PASSWORD_RESET_TOKEN_COOKIE_NAME
from users.exceptions.jwt_exceptions import JWTInvalidException
from users.services.jwt_service import JWTService


class HasPasswordChangeToken(BasePermission):
    """
    Allows access only to logged-in users who have a valid
    password-change temp token (OTP-gated) in their cookies.
    """

    message = "Password change OTP verification required."

    def has_permission(self, request, view) -> bool:  # type: ignore[override]
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            return False

        token = request.COOKIES.get(PASSWORD_RESET_TOKEN_COOKIE_NAME)
        if not token:
            return False

        try:
            data = JWTService.validate_password_reset_temp_token(token)
        except JWTInvalidException:
            return False

        # Optional: ensure the token was issued for this user
        sub = str(data.get("sub"))
        return sub == str(user.id)
