# =============================================================================
# Lessons Router
# =============================================================================
# This module provides API endpoints for driving lesson management.
#
# Endpoints:
#   POST   /api/lessons           - Create a new lesson
#   GET    /api/lessons           - List user's lessons
#   GET    /api/lessons/{id}      - Get lesson details
#   PUT    /api/lessons/{id}      - Update lesson
#   DELETE /api/lessons/{id}      - Delete lesson
#   POST   /api/lessons/{id}/end  - End an active lesson
#
# All endpoints require authentication and only allow access to the user's
# own lessons.
# =============================================================================

from typing import Annotated, Optional
from uuid import UUID
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.user import User
from app.models.lesson import Lesson
from app.schemas.lesson import (
    LessonCreate,
    LessonUpdate,
    LessonResponse,
    LessonListResponse,
)
from app.routers.auth import get_current_user


# =============================================================================
# Router Configuration
# =============================================================================

router = APIRouter(
    prefix="/api/lessons",
    tags=["Lessons"],
    responses={
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden - Cannot access other user's lessons"},
        404: {"description": "Lesson not found"},
    },
)


# =============================================================================
# Helper Functions
# =============================================================================

def lesson_to_response(lesson: Lesson) -> dict:
    """
    Convert a Lesson model to a response dictionary.

    Includes computed properties like duration and mistake count.

    Args:
        lesson: The Lesson model instance.

    Returns:
        dict: Lesson data for API response.
    """
    return {
        "id": lesson.id,
        "user_id": lesson.user_id,
        "instructor_name": lesson.instructor_name,
        "start_time": lesson.start_time,
        "end_time": lesson.end_time,
        "start_location": lesson.start_location,
        "end_location": lesson.end_location,
        "notes": lesson.notes,
        "tags": lesson.tags or [],
        "total_distance_km": float(lesson.total_distance_km) if lesson.total_distance_km else None,
        "avg_speed_kmh": float(lesson.avg_speed_kmh) if lesson.avg_speed_kmh else None,
        "max_speed_kmh": float(lesson.max_speed_kmh) if lesson.max_speed_kmh else None,
        "duration_minutes": lesson.duration_minutes,
        "is_active": lesson.is_active,
        "mistake_count": len(lesson.mistakes) if lesson.mistakes else 0,
        "created_at": lesson.created_at,
    }


# =============================================================================
# Lesson Endpoints
# =============================================================================

@router.post(
    "",
    response_model=LessonResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new lesson",
    description="""
    Create a new driving lesson session.

    When creating a lesson, you can optionally provide:
    - instructor_name: Name of the driving instructor
    - start_time: Start time (defaults to current time)
    - start_location: GeoJSON point of starting location
    - notes: Any notes about the lesson
    - tags: Tags for categorization (e.g., 'highway', 'night')

    The lesson will be marked as 'active' until it's ended.
    """,
)
async def create_lesson(
    lesson_data: LessonCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Create a new driving lesson.

    Args:
        lesson_data: Lesson creation data.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        dict: The created lesson data.
    """
    # Create new lesson
    new_lesson = Lesson(
        user_id=current_user.id,
        instructor_name=lesson_data.instructor_name,
        start_time=lesson_data.start_time or datetime.utcnow(),
        start_location=lesson_data.start_location,
        notes=lesson_data.notes,
        tags=lesson_data.tags,
    )

    # Save to database
    db.add(new_lesson)
    await db.commit()
    await db.refresh(new_lesson)

    return lesson_to_response(new_lesson)


@router.get(
    "",
    response_model=LessonListResponse,
    summary="List user's lessons",
    description="""
    Get a paginated list of the current user's lessons.

    Lessons are sorted by start_time in descending order (newest first).
    Use the 'active_only' parameter to filter for active lessons only.
    """,
)
async def list_lessons(
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    active_only: bool = Query(default=False, description="Only return active lessons"),
) -> LessonListResponse:
    """
    List the current user's lessons with pagination.

    Args:
        current_user: The authenticated user.
        db: Database session.
        page: Page number (1-indexed).
        page_size: Number of items per page.
        active_only: If True, only return lessons without end_time.

    Returns:
        LessonListResponse: Paginated list of lessons.
    """
    # Build base query
    query = (
        select(Lesson)
        .where(Lesson.user_id == current_user.id)
        .options(selectinload(Lesson.mistakes))
    )

    # Apply active filter if requested
    if active_only:
        query = query.where(Lesson.end_time.is_(None))

    # Get total count
    count_query = select(func.count()).select_from(
        query.subquery()
    )
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Apply pagination and sorting
    query = (
        query
        .order_by(Lesson.start_time.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )

    # Execute query
    result = await db.execute(query)
    lessons = result.scalars().all()

    # Calculate total pages
    total_pages = (total + page_size - 1) // page_size if total > 0 else 1

    return LessonListResponse(
        lessons=[lesson_to_response(lesson) for lesson in lessons],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get(
    "/{lesson_id}",
    response_model=LessonResponse,
    summary="Get lesson details",
    description="Retrieve detailed information about a specific lesson.",
)
async def get_lesson(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    include_mistakes: bool = Query(default=True, description="Include mistake details"),
) -> dict:
    """
    Get a specific lesson by ID.

    Args:
        lesson_id: UUID of the lesson to retrieve.
        current_user: The authenticated user.
        db: Database session.
        include_mistakes: Whether to include full mistake details.

    Returns:
        dict: The lesson data.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Query lesson with mistakes
    query = (
        select(Lesson)
        .where(Lesson.id == lesson_id)
        .options(selectinload(Lesson.mistakes))
    )
    result = await db.execute(query)
    lesson = result.scalar_one_or_none()

    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Check ownership
    if lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's lesson",
        )

    response = lesson_to_response(lesson)

    # Include full mistake details if requested
    if include_mistakes and lesson.mistakes:
        response["mistakes"] = [m.to_dict() for m in lesson.mistakes]

    return response


@router.put(
    "/{lesson_id}",
    response_model=LessonResponse,
    summary="Update lesson",
    description="""
    Update a lesson's details.

    All fields are optional - only provided fields will be updated.
    This can be used to:
    - Add or update notes
    - Set the end time
    - Update tags
    - Update computed statistics (distance, speed)
    """,
)
async def update_lesson(
    lesson_id: UUID,
    lesson_update: LessonUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Update a lesson.

    Args:
        lesson_id: UUID of the lesson to update.
        lesson_update: Fields to update.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        dict: The updated lesson data.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Query lesson
    query = (
        select(Lesson)
        .where(Lesson.id == lesson_id)
        .options(selectinload(Lesson.mistakes))
    )
    result = await db.execute(query)
    lesson = result.scalar_one_or_none()

    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Check ownership
    if lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot update other user's lesson",
        )

    # Update only provided fields
    update_data = lesson_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lesson, field, value)

    # Save changes
    await db.commit()
    await db.refresh(lesson)

    return lesson_to_response(lesson)


@router.post(
    "/{lesson_id}/end",
    response_model=LessonResponse,
    summary="End a lesson",
    description="""
    Mark a lesson as complete by setting the end time.

    If end_location is provided, it will be saved.
    Any notes can also be added at this point.
    """,
)
async def end_lesson(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    end_location: Optional[dict] = None,
    notes: Optional[str] = None,
) -> dict:
    """
    End an active lesson.

    Args:
        lesson_id: UUID of the lesson to end.
        current_user: The authenticated user.
        db: Database session.
        end_location: Optional GeoJSON point of ending location.
        notes: Optional notes to add.

    Returns:
        dict: The updated lesson data.

    Raises:
        HTTPException: 400 if lesson is already ended.
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Query lesson
    query = (
        select(Lesson)
        .where(Lesson.id == lesson_id)
        .options(selectinload(Lesson.mistakes))
    )
    result = await db.execute(query)
    lesson = result.scalar_one_or_none()

    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Check ownership
    if lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot end other user's lesson",
        )

    # Check if already ended
    if lesson.end_time is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Lesson is already ended",
        )

    # Update lesson
    lesson.end_time = datetime.utcnow()
    if end_location:
        lesson.end_location = end_location
    if notes:
        lesson.notes = (lesson.notes or "") + "\n" + notes if lesson.notes else notes

    # Save changes
    await db.commit()
    await db.refresh(lesson)

    return lesson_to_response(lesson)


@router.delete(
    "/{lesson_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete lesson",
    description="""
    Delete a lesson and all associated data.

    This will also delete all mistakes and route points associated
    with the lesson. This action is irreversible.
    """,
)
async def delete_lesson(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a lesson.

    Args:
        lesson_id: UUID of the lesson to delete.
        current_user: The authenticated user.
        db: Database session.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Query lesson
    result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = result.scalar_one_or_none()

    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found",
        )

    # Check ownership
    if lesson.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot delete other user's lesson",
        )

    # Delete lesson (cascades to related records)
    await db.delete(lesson)
    await db.commit()
