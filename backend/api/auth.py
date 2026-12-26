"""
Registration, login, logout and current-user endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.config import settings
from db.database import get_db
from models.auth_models import (
    LoginRequest,
    RegisterRequest,
    UserResponse,
)
from models.user import User
from services.password_service import hash_password, verify_password
from services.token_service import create_access_token
from api.deps.auth import get_current_user
from core.rate_limiter import limiter

from services.csrf_service import (
    CSRF_TOKEN_MAX_AGE,
    create_csrf_token,
    verify_csrf_token,
)
from middleware.csrf import CSRF_COOKIE_NAME

router = APIRouter(prefix="/auth", tags=["Authentication"])

COOKIE_NAME = "access_token"

@router.get("/csrf")
def get_csrf_token(request: Request, response: Response):
    existing_token = request.cookies.get(CSRF_COOKIE_NAME)

    if existing_token and verify_csrf_token(existing_token):
        token = existing_token
    else:
        token = create_csrf_token()

    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite="lax",
        max_age=CSRF_TOKEN_MAX_AGE,
        path="/",
    )

    return {"csrf_token": token}
def set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    email = str(payload.email).strip().lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        first_name=payload.first_name.strip(),
        last_name=payload.last_name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
    )

    if not user.first_name or not user.last_name:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="First name and last name cannot be empty.",
        )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    token = create_access_token(
        user.id,
        user.token_version,
    )
    set_auth_cookie(response, token)

    return user


@router.post("/login", response_model=UserResponse)
@limiter.limit("5/minute")
def login(
    request: Request,
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    email = str(payload.email).strip().lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if (
        user is None
        or not verify_password(payload.password, user.password_hash)
        or not user.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_access_token(
        user.id,
        user.token_version,
    )
    set_auth_cookie(response, token)

    return user


@router.post("/logout")
def logout(
    response: Response,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Invalidate all previously issued tokens for this user.
    current_user.token_version += 1
    db.commit()

    response.delete_cookie(
        key=COOKIE_NAME,
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite="lax",
        path="/",
    )

    return {
        "success": True,
        "message": "Logged out successfully.",
    }


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user
