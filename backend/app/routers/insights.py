# =============================================================================
# Insights Router
# =============================================================================
# This module provides API endpoints for AI-powered insights and
# readiness score calculation.
#
# Endpoints:
#   GET  /api/users/{id}/insights     - Get user's insights history
#   GET  /api/users/{id}/readiness    - Get current readiness score
#   POST /api/insights/generate       - Generate new insight
#   GET  /api/insights/{id}           - Get specific insight
#   GET  /api/insights/weekly         - Get weekly summary
#
# All endpoints require authentication.
# =============================================================================

from datetime import date, timedelta
from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.insight import Insight
from app.schemas.insight import (
    InsightResponse,
    InsightGenerateRequest,
    ReadinessResponse,
    InsightListResponse,
)
from app.routers.auth import get_current_user
from app.services.readiness_service import ReadinessService
from app.services.ai_service import AIService


# =============================================================================
# Router Configuration
# =============================================================================

router = APIRouter(
    tags=["Insights"],
    responses={
        401: {"description": "Unauthorized"},
        404: {"description": "Resource not found"},
    },
)


# =============================================================================
# Helper Functions
# =============================================================================

def get_readiness_label(score: int) -> str:
    """
    Convert a readiness score to a human-readable label.

    Args:
        score: Readiness score (0-100).

    Returns:
        str: Human-readable label.
    """
    if score >= 90:
        return "Excellent - Ready for exam"
    elif score >= 75:
        return "Good - Almost ready"
    elif score >= 60:
        return "Progressing - More practice needed"
    elif score >= 40:
        return "Developing - Focus on weak areas"
    else:
        return "Beginner - Continue practicing"


# =============================================================================
# Readiness Score Endpoints
# =============================================================================

@router.get(
    "/api/users/{user_id}/readiness",
    response_model=ReadinessResponse,
    summary="Get current readiness score",
    description="""
    Get the current driving exam readiness score for a user.

    Returns the score along with a label, trend, and top priority areas.
    This is a quick endpoint for displaying the score without full insight details.
    """,
)
async def get_readiness_score(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    period_days: int = Query(default=30, ge=7, le=365, description="Days to analyze"),
) -> ReadinessResponse:
    """
    Get the current readiness score for a user.

    Args:
        user_id: UUID of the user.
        current_user: The authenticated user.
        db: Database session.
        period_days: Number of days to analyze.

    Returns:
        ReadinessResponse: Current score and key insights.

    Raises:
        HTTPException: 403 if accessing another user's data.
    """
    # Verify ownership
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's readiness score",
        )

    # Calculate readiness
    readiness_service = ReadinessService(db)
    analysis = await readiness_service.get_detailed_analysis(user_id, period_days)

    score = analysis["readiness_score"]

    # Get previous score for comparison
    result = await db.execute(
        select(Insight)
        .where(Insight.user_id == user_id)
        .order_by(Insight.created_at.desc())
        .limit(1)
    )
    last_insight = result.scalar_one_or_none()

    change = None
    if last_insight:
        change = score - last_insight.readiness_score

    # Get top weakness and strength
    top_weakness = None
    top_strength = None

    if analysis["weaknesses"]:
        top_weakness = analysis["weaknesses"][0].get("area")

    if analysis["strengths"]:
        top_strength = analysis["strengths"][0].get("area")

    # Generate a quick recommendation
    ai_service = AIService()
    recommendations = ai_service._generate_default_recommendations(analysis)
    top_recommendation = recommendations[0]["text"] if recommendations else None

    return ReadinessResponse(
        readiness_score=score,
        readiness_label=get_readiness_label(score),
        change_from_previous=change,
        last_updated=last_insight.created_at if last_insight else None,
        top_weakness=top_weakness,
        top_strength=top_strength,
        recommendation=top_recommendation,
    )


# =============================================================================
# Insight Generation Endpoints
# =============================================================================

@router.post(
    "/api/insights/generate",
    response_model=InsightResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Generate new insight",
    description="""
    Generate a new AI-powered insight for the current user.

    This analyzes the user's lesson history and generates:
    - Readiness score
    - AI summary of performance
    - Identified strengths and weaknesses
    - Practice recommendations

    The insight is saved for future reference.
    """,
)
async def generate_insight(
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    request: InsightGenerateRequest = InsightGenerateRequest(),
) -> InsightResponse:
    """
    Generate a new insight for the current user.

    Args:
        current_user: The authenticated user.
        db: Database session.
        request: Generation options (period, force regenerate).

    Returns:
        InsightResponse: The generated insight.
    """
    # Check if recent insight exists (within 24 hours)
    if not request.force_regenerate:
        result = await db.execute(
            select(Insight)
            .where(Insight.user_id == current_user.id)
            .order_by(Insight.created_at.desc())
            .limit(1)
        )
        recent_insight = result.scalar_one_or_none()

        if recent_insight:
            time_diff = date.today() - recent_insight.period_end
            if time_diff.days < 1:
                # Return existing insight
                return InsightResponse(
                    id=recent_insight.id,
                    user_id=recent_insight.user_id,
                    period_start=recent_insight.period_start,
                    period_end=recent_insight.period_end,
                    readiness_score=recent_insight.readiness_score,
                    readiness_label=get_readiness_label(recent_insight.readiness_score),
                    summary_text=recent_insight.summary_text,
                    strengths=recent_insight.strengths or [],
                    weaknesses=recent_insight.weaknesses or [],
                    recommendations=recent_insight.recommendations or [],
                    lesson_count=recent_insight.lesson_count or 0,
                    total_mistakes=recent_insight.total_mistakes or 0,
                    category_breakdown=None,
                    trend_data=None,
                    created_at=recent_insight.created_at,
                )

    # Get detailed analysis
    readiness_service = ReadinessService(db)
    analysis = await readiness_service.get_detailed_analysis(
        current_user.id,
        request.period_days,
    )

    # Generate AI summary
    ai_service = AIService()
    ai_result = await ai_service.generate_summary(analysis)

    # Create insight record
    period_end = date.today()
    period_start = period_end - timedelta(days=request.period_days)

    new_insight = Insight(
        user_id=current_user.id,
        period_start=period_start,
        period_end=period_end,
        readiness_score=analysis["readiness_score"],
        summary_text=ai_result["summary_text"],
        strengths=ai_result["strengths"],
        weaknesses=ai_result["weaknesses"],
        recommendations=ai_result["recommendations"],
        lesson_count=analysis["lesson_count"],
        total_mistakes=analysis["total_mistakes"],
        category_breakdown=analysis["mistakes_by_category"],
        trend_data=None,  # Could add historical trend data here
    )

    db.add(new_insight)
    await db.commit()
    await db.refresh(new_insight)

    return InsightResponse(
        id=new_insight.id,
        user_id=new_insight.user_id,
        period_start=new_insight.period_start,
        period_end=new_insight.period_end,
        readiness_score=new_insight.readiness_score,
        readiness_label=get_readiness_label(new_insight.readiness_score),
        summary_text=new_insight.summary_text,
        strengths=new_insight.strengths or [],
        weaknesses=new_insight.weaknesses or [],
        recommendations=new_insight.recommendations or [],
        lesson_count=new_insight.lesson_count or 0,
        total_mistakes=new_insight.total_mistakes or 0,
        category_breakdown=None,
        trend_data=None,
        created_at=new_insight.created_at,
    )


@router.get(
    "/api/users/{user_id}/insights",
    response_model=InsightListResponse,
    summary="Get user's insight history",
    description="Retrieve the history of generated insights for a user.",
)
async def get_user_insights(
    user_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    limit: int = Query(default=10, ge=1, le=50, description="Max insights to return"),
) -> InsightListResponse:
    """
    Get insight history for a user.

    Args:
        user_id: UUID of the user.
        current_user: The authenticated user.
        db: Database session.
        limit: Maximum number of insights to return.

    Returns:
        InsightListResponse: List of insights.

    Raises:
        HTTPException: 403 if accessing another user's data.
    """
    # Verify ownership
    if user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's insights",
        )

    # Get insights
    result = await db.execute(
        select(Insight)
        .where(Insight.user_id == user_id)
        .order_by(Insight.created_at.desc())
        .limit(limit)
    )
    insights = list(result.scalars().all())

    # Get total count
    count_result = await db.execute(
        select(func.count()).select_from(Insight).where(Insight.user_id == user_id)
    )
    total = count_result.scalar() or 0

    return InsightListResponse(
        insights=[
            InsightResponse(
                id=i.id,
                user_id=i.user_id,
                period_start=i.period_start,
                period_end=i.period_end,
                readiness_score=i.readiness_score,
                readiness_label=get_readiness_label(i.readiness_score),
                summary_text=i.summary_text,
                strengths=i.strengths or [],
                weaknesses=i.weaknesses or [],
                recommendations=i.recommendations or [],
                lesson_count=i.lesson_count or 0,
                total_mistakes=i.total_mistakes or 0,
                category_breakdown=None,
                trend_data=None,
                created_at=i.created_at,
            )
            for i in insights
        ],
        total=total,
    )


@router.get(
    "/api/insights/{insight_id}",
    response_model=InsightResponse,
    summary="Get specific insight",
    description="Retrieve a specific insight by ID.",
)
async def get_insight(
    insight_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> InsightResponse:
    """
    Get a specific insight by ID.

    Args:
        insight_id: UUID of the insight.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        InsightResponse: The requested insight.

    Raises:
        HTTPException: 403 if accessing another user's insight.
        HTTPException: 404 if insight not found.
    """
    result = await db.execute(
        select(Insight).where(Insight.id == insight_id)
    )
    insight = result.scalar_one_or_none()

    if not insight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Insight not found",
        )

    # Verify ownership
    if insight.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot access other user's insight",
        )

    return InsightResponse(
        id=insight.id,
        user_id=insight.user_id,
        period_start=insight.period_start,
        period_end=insight.period_end,
        readiness_score=insight.readiness_score,
        readiness_label=get_readiness_label(insight.readiness_score),
        summary_text=insight.summary_text,
        strengths=insight.strengths or [],
        weaknesses=insight.weaknesses or [],
        recommendations=insight.recommendations or [],
        lesson_count=insight.lesson_count or 0,
        total_mistakes=insight.total_mistakes or 0,
        category_breakdown=list(insight.category_breakdown.items()) if insight.category_breakdown else None,
        trend_data=insight.trend_data,
        created_at=insight.created_at,
    )


@router.get(
    "/api/insights/weekly",
    response_model=InsightResponse,
    summary="Get weekly summary",
    description="""
    Get or generate a weekly insight summary.

    This is useful for weekly notification triggers and dashboard displays.
    """,
)
async def get_weekly_insight(
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> InsightResponse:
    """
    Get the weekly insight summary.

    Args:
        current_user: The authenticated user.
        db: Database session.

    Returns:
        InsightResponse: Weekly insight.
    """
    # Check for existing weekly insight
    week_start = date.today() - timedelta(days=date.today().weekday())

    result = await db.execute(
        select(Insight)
        .where(
            Insight.user_id == current_user.id,
            Insight.period_start >= week_start,
        )
        .order_by(Insight.created_at.desc())
        .limit(1)
    )
    existing = result.scalar_one_or_none()

    if existing:
        return InsightResponse(
            id=existing.id,
            user_id=existing.user_id,
            period_start=existing.period_start,
            period_end=existing.period_end,
            readiness_score=existing.readiness_score,
            readiness_label=get_readiness_label(existing.readiness_score),
            summary_text=existing.summary_text,
            strengths=existing.strengths or [],
            weaknesses=existing.weaknesses or [],
            recommendations=existing.recommendations or [],
            lesson_count=existing.lesson_count or 0,
            total_mistakes=existing.total_mistakes or 0,
            category_breakdown=None,
            trend_data=None,
            created_at=existing.created_at,
        )

    # Generate new weekly insight
    request = InsightGenerateRequest(period_days=7, force_regenerate=True)
    return await generate_insight(current_user, db, request)
