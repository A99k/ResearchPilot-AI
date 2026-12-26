
"""
JWT access token creation and validation.
"""

from datetime import datetime, timedelta, timezone

import jwt

from core.config import settings


def create_access_token(
    user_id: int,
    token_version: int = 0,
) -> str:
    """Create a signed JWT access token."""

    if not settings.JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY is missing from backend/.env")

    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "ver": token_version,
        "exp": expires_at,
        "iat": datetime.now(timezone.utc),
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> tuple[int, int] | None:
    """Validate a JWT and return its user ID and token version."""

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )

        user_id = payload.get("sub")
        token_version = payload.get("ver")

        if not user_id or type(token_version) is not int:
            return None

        user_id = int(user_id)

        if user_id <= 0 or token_version < 0:
            return None

        return user_id, token_version

    except (jwt.InvalidTokenError, ValueError, TypeError):
        return None
