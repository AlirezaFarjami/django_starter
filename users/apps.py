from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "users"

    def ready(self) -> None:
        # Register the drf-spectacular auth extension for CookieJWTAuthentication.
        from users import openapi  # noqa: F401
