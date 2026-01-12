# =============================================================================
# Users Router
# =============================================================================
# This module provides API endpoints for user profile management.
#
# Endpoints:
#   GET    /api/users/{user_id}  - Get user profile by ID
#   PUT    /api/users/{user_id}  - Update user profile
#   DELETE /api/users/{user_id}  - Delete user account
#
# Note: All endpoints require authentication.
# =============================================================================

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.routers.auth import get_current_user


# =============================================================================
# Router Configuration
# =============================================================================

router = APIRouter(
    prefix="/api/users",
    tags=["Users"],
    responses={
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden - Cannot access other user's data"},
        404: {"description": "User not found"},
    },
)


# =============================================================================
# User Endpoints
# =============================================================================

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user profile",
    description="Retrieve a user's profile by their ID. Users can only access their own profile.",
)
async def get_user(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get a user's profile by ID.

    Users can only retrieve their own profile. Attempting to access
    another user's profile will result in a 403 Forbidden error.

    Args:
        user_id: UUID of the user to retrieve.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        User: The requested user's profile.

    Raises:
        HTTPException: 403 if accessing another user's profile.
        HTTPException: 404 if user not found.
    """
    # Check if user is accessing their own profile
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's profile",
        )

    # Retrieve user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user profile",
    description="""
    Update a user's profile information.

    Only the authenticated user can update their own profile.
    All fields are optional - only provided fields will be updated.
    """,
)
async def update_user(
    user_id: UUID,
    user_update: UserUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Update a user's profile.

    Args:
        user_id: UUID of the user to update.
        user_update: Profile fields to update.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        User: The updated user profile.

    Raises:
        HTTPException: 403 if updating another user's profile.
        HTTPException: 404 if user not found.
    """
    # Check if user is updating their own profile
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update other user's profile",
        )

    # Retrieve user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Update only provided fields
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    # Save changes
    await db.commit()
    await db.refresh(user)

    return user


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user account",
    description="""
    Delete a user account and all associated data.

    This action is irreversible. All lessons, mistakes, route points,
    and insights will be permanently deleted.
    """,
)
async def delete_user(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a user account.

    Cascading delete will remove all associated data (lessons, mistakes, etc.).

    Args:
        user_id: UUID of the user to delete.
        current_user: The authenticated user.
        db: Database session.

    Raises:
        HTTPException: 403 if deleting another user's account.
        HTTPException: 404 if user not found.
    """
    # Check if user is deleting their own account
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete other user's account",
        )

    # Retrieve user from database
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    # Delete user (cascades to related records)
    await db.delete(user)
    await db.commit()
