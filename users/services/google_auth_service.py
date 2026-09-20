from typing import Any

from google.auth.transport import requests
from google.oauth2 import id_token

from config.constants import GOOGLE_CLIENT_ID


class GoogleAuthService:
    @staticmethod
    def verify_id_token(token: str) -> dict[str, Any]:
        try:
            idinfo = id_token.verify_oauth2_token(
                token,
                requests.Request(),
                GOOGLE_CLIENT_ID,
            )
            return dict(idinfo)
        except Exception as exc:
            raise ValueError("Invalid Google token") from exc
