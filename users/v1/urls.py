from django.urls import path

from .views.auth_views import LogoutView, PasswordLoginView, TokenRefreshView
from .views.djoser_views import CustomUserViewSet
from .views.google_login_view import GoogleLoginView
from .views.otp_views import SendOTPView, VerifyOTPView
from .views.password_change_views import (
    PasswordChangeCompleteView,
    PasswordChangeRequestOTPView,
    PasswordChangeVerifyOTPView,
    PasswordChangeView,
)

app_name = "users_v1"

me_view = CustomUserViewSet.as_view({"get": "me", "patch": "me"})
upsert_identifier_view = CustomUserViewSet.as_view({"post": "upsert_identifier"})

urlpatterns = [
    path("login/", PasswordLoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("refresh/", TokenRefreshView.as_view(), name="refresh"),
    path("otp/send/", SendOTPView.as_view(), name="send-otp"),
    path("otp/verify/", VerifyOTPView.as_view(), name="verify-otp"),
    path(
        "password-change/request-otp/",
        PasswordChangeRequestOTPView.as_view(),
        name="password-change-request-otp",
    ),
    path(
        "password-change/verify-otp/",
        PasswordChangeVerifyOTPView.as_view(),
        name="password-change-verify-otp",
    ),
    path(
        "password-change/complete/",
        PasswordChangeCompleteView.as_view(),
        name="password-change-complete",
    ),
    path(
        "password-change/with-old-password/",
        PasswordChangeView.as_view(),
        name="password-change-with-old-password",
    ),
    path("upsert-identifier/", upsert_identifier_view, name="upsert-identifier"),
    path("me/", me_view, name="me"),
    path("google/", GoogleLoginView.as_view(), name="google-login"),
]
