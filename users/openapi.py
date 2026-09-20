from drf_spectacular.extensions import OpenApiAuthenticationExtension


class CookieJWTAuthScheme(OpenApiAuthenticationExtension):
    """Teaches drf-spectacular how to document CookieJWTAuthentication, which it
    can't introspect on its own. Auth is the `access_token` http-only cookie set
    by POST /auth/login/ (the browser sends it automatically, so Swagger's "Try
    it out" works once you're logged in); a `JWT <token>` Authorization header is
    the documented fallback."""

    target_class = "users.authentication.CookieJWTAuthentication"
    name = ["cookieJWT", "headerJWT"]

    def get_security_definition(self, auto_schema):
        return [
            {"type": "apiKey", "in": "cookie", "name": "access_token"},
            {
                "type": "http",
                "scheme": "bearer",
                "bearerFormat": "JWT",
                "description": "Use 'JWT <access token>' in the Authorization header.",
            },
        ]
