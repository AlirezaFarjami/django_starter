from rest_framework_simplejwt.authentication import JWTAuthentication


class CookieJWTAuthentication(JWTAuthentication):
    """
    JWT authentication that first tries the Authorization header and,
    if missing, falls back to the `access_token` HTTP-only cookie.
    """

    def authenticate(self, request):
        # Prefer standard Authorization header if present
        header = self.get_header(request)
        if header is not None:
            return super().authenticate(request)

        # Fallback to cookie-based access token
        raw_token = request.COOKIES.get("access_token")
        if raw_token is None:
            return None

        # SimpleJWT expects a bytes token here
        validated_token = self.get_validated_token(raw_token.encode())
        return self.get_user(validated_token), validated_token
