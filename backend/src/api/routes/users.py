from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select

from src.api.deps import CurrentUser, DBSession, RoleChecker
from src.core.schemas import UserCreate, UserResponse, UserBase
from src.core.security import get_password_hash
from src.db.models import User, UserRole

router = APIRouter()

# Admin Only Dependency
admin_only = RoleChecker([UserRole.ADMIN])


@router.get("", response_model=list[UserResponse], dependencies=[Depends(admin_only)])
async def read_users(
    db: DBSession,
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve all users. Admin only.
    """
    stmt = select(User).offset(skip).limit(limit)
    users = await db.execute(stmt)
    return users.scalars().all()


@router.post("", response_model=UserResponse, dependencies=[Depends(admin_only)])
async def create_user_by_admin(
    *,
    db: DBSession,
    user_in: UserCreate,
) -> Any:
    """
    Create a new user (Admin only).
    Useful for manually adding users without going through public registration.
    """
    # Check email uniqueness
    stmt = select(User).where(User.email == user_in.email)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=400,
            detail="The user with this email already exists in the system.",
        )

    # Check device_id uniqueness
    stmt = select(User).where(User.device_id == user_in.device_id)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
         raise HTTPException(
            status_code=400,
            detail="The device ID is already registered.",
        )

    user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        name=user_in.name,
        device_id=user_in.device_id,
        role=UserRole.USER, # Defaults to User, optional could extend schema to allow role selection
        age=user_in.age,
        weight_kg=user_in.weight_kg,
        height_cm=user_in.height_cm,
        activity_level=user_in.activity_level
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.delete("/{user_id}", response_model=UserResponse, dependencies=[Depends(admin_only)])
async def delete_user(
    *,
    db: DBSession,
    user_id: UUID,
    current_user: CurrentUser,
) -> Any:
    """
    Delete a user. Admin only.
    """
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )
    
    # Optional: Prevent self-deletion
    if user.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Users cannot delete themselves",
        )

    await db.delete(user)
    await db.commit()
    return user
