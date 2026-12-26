
"""
Authentication dependencies for protected API endpoints.
"""

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from db.database import get_db
from models.user import User
from services.token_service import decode_access_token



def get_current_user(
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Get the currently authenticated user."""

    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not access_token:
        raise credentials_error

    token_data = decode_access_token(access_token)

    if token_data is None:
        raise credentials_error

    user_id, token_version = token_data

    user = db.scalar(
        select(User).where(User.id == user_id)
    )

    if (
        user is None
        or not user.is_active
        or user.token_version != token_version
    ):
        raise credentials_error

    return user
