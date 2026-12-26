import hashlib
import hmac
import secrets
import time

from core.config import settings


CSRF_TOKEN_MAX_AGE = 3600


def _sign(payload: str) -> str:
    secret = settings.JWT_SECRET_KEY

    if not secret:
        raise RuntimeError("JWT_SECRET_KEY is missing.")

    return hmac.new(
        secret.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def create_csrf_token() -> str:
    timestamp = str(int(time.time()))
    nonce = secrets.token_urlsafe(32)

    payload = f"{timestamp}.{nonce}"
    signature = _sign(payload)

    return f"{payload}.{signature}"


def verify_csrf_token(token: str) -> bool:
    if not token or not isinstance(token, str):
        return False

    try:
        timestamp, nonce, signature = token.split(".", 2)

        issued_at = int(timestamp)

        if not nonce or issued_at > int(time.time()):
            return False

        if int(time.time()) - issued_at > CSRF_TOKEN_MAX_AGE:
            return False

        payload = f"{timestamp}.{nonce}"
        expected_signature = _sign(payload)

        return hmac.compare_digest(signature, expected_signature)

    except (ValueError, TypeError):
        return False
