# =============================================================================
# Mistakes Router
# =============================================================================
# This module provides API endpoints for mistake tracking during lessons.
#
# Endpoints:
#   POST   /api/lessons/{id}/mistakes     - Add mistake to lesson
#   GET    /api/lessons/{id}/mistakes     - List lesson's mistakes
#   GET    /api/mistakes/categories       - List all mistake categories
#   GET    /api/mistakes/{id}             - Get mistake details
#   PUT    /api/mistakes/{id}             - Update mistake
#   DELETE /api/mistakes/{id}             - Delete mistake
#
# All endpoints require authentication.
# =============================================================================

from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.user import User
from app.models.lesson import Lesson
from app.models.mistake import Mistake, MistakeCategory
from app.schemas.mistake import (
    MistakeCreate,
    MistakeUpdate,
    MistakeResponse,
    MistakeCategoryResponse,
)
from app.routers.auth import get_current_user
from app.utils.constants import MISTAKE_CATEGORIES


# =============================================================================
# Router Configuration
# =============================================================================

router = APIRouter(
    tags=["Mistakes"],
    responses={
        401: {"description": "Unauthorized"},
        404: {"description": "Resource not found"},
    },
)


# =============================================================================
# Helper Functions
# =============================================================================

async def ensure_categories_exist(db: AsyncSession) -> None:
    """
    Ensure all default mistake categories exist in the database.

    This seeds the database with default categories if they don't exist.
    Called on first request to the categories endpoint.

    Args:
        db: Database session.
    """
    # Check if categories exist
    result = await db.execute(select(func.count()).select_from(MistakeCategory))
    count = result.scalar() or 0

    if count == 0:
        # Seed default categories
        for cat_data in MISTAKE_CATEGORIES:
            category = MistakeCategory(
                name=cat_data["name"],
                display_name=cat_data["display_name"],
                description=cat_data["description"],
                is_manual_only=cat_data["is_manual_only"],
                default_severity=cat_data["default_severity"],
                is_active=True,
            )
            db.add(category)
        await db.commit()


async def verify_lesson_ownership(
    lesson_id: UUID,
    user_id: UUID,
    db: AsyncSession,
) -> Lesson:
    """
    Verify that a lesson exists and belongs to the given user.

    Args:
        lesson_id: UUID of the lesson.
        user_id: UUID of the user who should own the lesson.
        db: Database session.

    Returns:
        Lesson: The verified lesson.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = result.scalar_one_or_none()

    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    if lesson.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's lesson",
        )

    return lesson


# =============================================================================
# Category Endpoints
# =============================================================================

@router.get(
    "/api/mistakes/categories",
    response_model=List[MistakeCategoryResponse],
    summary="List mistake categories",
    description="""
    Get all available mistake categories.

    Categories can be filtered by:
    - manual_only: Only show categories for manual transmission
    - active_only: Only show active categories (default: true)

    Categories are dynamically loaded from the database, allowing new
    categories to be added without code changes.
    """,
)
async def list_categories(
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    active_only: bool = Query(default=True, description="Only active categories"),
    for_manual: bool = Query(default=True, description="Include manual-only categories"),
) -> List[MistakeCategory]:
    """
    List all available mistake categories.

    Args:
        current_user: The authenticated user.
        db: Database session.
        active_only: Filter to only active categories.
        for_manual: Include categories specific to manual transmission.

    Returns:
        List[MistakeCategory]: List of available categories.
    """
    # Ensure default categories exist
    await ensure_categories_exist(db)

    # Build query
    query = select(MistakeCategory)

    if active_only:
        query = query.where(MistakeCategory.is_active == True)

    if not for_manual:
        query = query.where(MistakeCategory.is_manual_only == False)

    # Execute and return
    result = await db.execute(query.order_by(MistakeCategory.display_name))
    return list(result.scalars().all())


# =============================================================================
# Lesson Mistake Endpoints
# =============================================================================

@router.post(
    "/api/lessons/{lesson_id}/mistakes",
    response_model=MistakeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add mistake to lesson",
    description="""
    Record a driving mistake during a lesson.

    Provide the category_id, severity (1-5), and optionally:
    - description: What happened
    - timestamp: When it occurred (defaults to now)
    - location: GeoJSON point where it occurred
    """,
)
async def create_mistake(
    lesson_id: UUID,
    mistake_data: MistakeCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> Mistake:
    """
    Add a mistake to a lesson.

    Args:
        lesson_id: UUID of the lesson.
        mistake_data: Mistake data to create.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        Mistake: The created mistake.

    Raises:
        HTTPException: 400 if category doesn't exist.
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Verify lesson ownership
    await verify_lesson_ownership(lesson_id, current_user.id, db)

    # Verify category exists
    result = await db.execute(
        select(MistakeCategory).where(MistakeCategory.id == mistake_data.category_id)
    )
    category = result.scalar_one_or_none()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with ID {mistake_data.category_id} not found",
        )

    # Create mistake
    new_mistake = Mistake(
        lesson_id=lesson_id,
        category_id=mistake_data.category_id,
        description=mistake_data.description,
        severity=mistake_data.severity,
        timestamp=mistake_data.timestamp,
        location=mistake_data.location,
    )

    db.add(new_mistake)
    await db.commit()

    # Refresh with category relationship
    await db.refresh(new_mistake)
    result = await db.execute(
        select(Mistake)
        .where(Mistake.id == new_mistake.id)
        .options(selectinload(Mistake.category))
    )
    return result.scalar_one()


@router.get(
    "/api/lessons/{lesson_id}/mistakes",
    response_model=List[MistakeResponse],
    summary="List lesson's mistakes",
    description="Get all mistakes recorded for a specific lesson.",
)
async def list_lesson_mistakes(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> List[Mistake]:
    """
    List all mistakes for a lesson.

    Args:
        lesson_id: UUID of the lesson.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        List[Mistake]: List of mistakes for the lesson.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Verify lesson ownership
    await verify_lesson_ownership(lesson_id, current_user.id, db)

    # Query mistakes with categories
    query = (
        select(Mistake)
        .where(Mistake.lesson_id == lesson_id)
        .options(selectinload(Mistake.category))
        .order_by(Mistake.timestamp.desc())
    )

    result = await db.execute(query)
    return list(result.scalars().all())


# =============================================================================
# Individual Mistake Endpoints
# =============================================================================

@router.get(
    "/api/mistakes/{mistake_id}",
    response_model=MistakeResponse,
    summary="Get mistake details",
    description="Retrieve detailed information about a specific mistake.",
)
async def get_mistake(
    mistake_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> Mistake:
    """
    Get a specific mistake by ID.

    Args:
        mistake_id: UUID of the mistake.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        Mistake: The requested mistake.

    Raises:
        HTTPException: 403 if mistake belongs to another user.
        HTTPException: 404 if mistake not found.
    """
    # Query mistake with lesson and category
    query = (
        select(Mistake)
        .where(Mistake.id == mistake_id)
        .options(
            selectinload(Mistake.category),
            selectinload(Mistake.lesson),
        )
    )
    result = await db.execute(query)
    mistake = result.scalar_one_or_none()

    if not mistake:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mistake not found",
        )

    # Verify ownership through lesson
    if mistake.lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's mistake",
        )

    return mistake


@router.put(
    "/api/mistakes/{mistake_id}",
    response_model=MistakeResponse,
    summary="Update mistake",
    description="Update a mistake's details. All fields are optional.",
)
async def update_mistake(
    mistake_id: UUID,
    mistake_update: MistakeUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> Mistake:
    """
    Update a mistake.

    Args:
        mistake_id: UUID of the mistake to update.
        mistake_update: Fields to update.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        Mistake: The updated mistake.

    Raises:
        HTTPException: 403 if mistake belongs to another user.
        HTTPException: 404 if mistake not found.
    """
    # Query mistake with lesson
    query = (
        select(Mistake)
        .where(Mistake.id == mistake_id)
        .options(
            selectinload(Mistake.category),
            selectinload(Mistake.lesson),
        )
    )
    result = await db.execute(query)
    mistake = result.scalar_one_or_none()

    if not mistake:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mistake not found",
        )

    # Verify ownership through lesson
    if mistake.lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update other user's mistake",
        )

    # If changing category, verify it exists
    update_data = mistake_update.model_dump(exclude_unset=True)
    if "category_id" in update_data:
        cat_result = await db.execute(
            select(MistakeCategory).where(
                MistakeCategory.id == update_data["category_id"]
            )
        )
        if not cat_result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Category with ID {update_data['category_id']} not found",
            )

    # Update fields
    for field, value in update_data.items():
        setattr(mistake, field, value)

    await db.commit()
    await db.refresh(mistake)

    return mistake


@router.delete(
    "/api/mistakes/{mistake_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete mistake",
    description="Delete a mistake record.",
)
async def delete_mistake(
    mistake_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a mistake.

    Args:
        mistake_id: UUID of the mistake to delete.
        current_user: The authenticated user.
        db: Database session.

    Raises:
        HTTPException: 403 if mistake belongs to another user.
        HTTPException: 404 if mistake not found.
    """
    # Query mistake with lesson
    query = (
        select(Mistake)
        .where(Mistake.id == mistake_id)
        .options(selectinload(Mistake.lesson))
    )
    result = await db.execute(query)
    mistake = result.scalar_one_or_none()

    if not mistake:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Mistake not found",
        )

    # Verify ownership through lesson
    if mistake.lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete other user's mistake",
        )

    await db.delete(mistake)
    await db.commit()
