"""
User profile endpoints.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps.auth import get_current_user
from db.database import get_db
from models.auth_models import ProfileUpdateRequest, UserResponse
from models.user import User


router = APIRouter(prefix="/users", tags=["User Profile"])


@router.get("/me", response_model=UserResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.patch("/me", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    current_user.first_name = payload.first_name.strip()
    current_user.last_name = payload.last_name.strip()

    if not current_user.first_name or not current_user.last_name:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="First name and last name cannot be empty.",
        )

    db.commit()
    db.refresh(current_user)

    return current_user
