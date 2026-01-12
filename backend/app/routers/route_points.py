# =============================================================================
# Route Points Router
# =============================================================================
# This module provides API endpoints for GPS route tracking during lessons.
#
# Endpoints:
#   POST /api/lessons/{id}/route-points        - Bulk upload GPS points
#   GET  /api/lessons/{id}/route-points        - Get lesson route points
#   GET  /api/lessons/{id}/route-points/stats  - Get route statistics
#   GET  /api/lessons/{id}/route-points/geojson - Get route as GeoJSON
#
# Performance Note:
#   Route points are designed for bulk operations as GPS data can be
#   voluminous (1 point per 2 seconds = 1800 points/hour).
# =============================================================================

from typing import Annotated, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.lesson import Lesson
from app.models.route_point import RoutePoint
from app.schemas.route_point import (
    RoutePointBulkCreate,
    RoutePointResponse,
    RouteStatistics,
    RouteGeoJSON,
    RouteListResponse,
)
from app.routers.auth import get_current_user
from app.utils.geo_utils import (
    calculate_route_statistics,
    classify_segment,
    classify_route_segments,
)
from app.utils.constants import SegmentType


# =============================================================================
# Router Configuration
# =============================================================================

router = APIRouter(
    prefix="/api/lessons/{lesson_id}/route-points",
    tags=["Route Points"],
    responses={
        401: {"description": "Unauthorized"},
        404: {"description": "Lesson not found"},
    },
)


# =============================================================================
# Helper Functions
# =============================================================================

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


def points_to_dicts(points: List[RoutePoint]) -> List[dict]:
    """
    Convert RoutePoint objects to dictionaries for statistics calculation.

    Args:
        points: List of RoutePoint model instances.

    Returns:
        List of dictionaries with point data.
    """
    return [
        {
            "latitude": float(p.latitude) if p.latitude else 0,
            "longitude": float(p.longitude) if p.longitude else 0,
            "timestamp": p.timestamp,
            "speed_kmh": float(p.speed_kmh) if p.speed_kmh else 0,
        }
        for p in points
    ]


# =============================================================================
# Route Point Endpoints
# =============================================================================

@router.post(
    "",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
    summary="Bulk upload route points",
    description="""
    Upload multiple GPS route points at once.

    This endpoint is optimized for batch uploads from the mobile app.
    Points should include timestamp, latitude, longitude, and optionally speed.

    Maximum 1000 points per request. For longer routes, make multiple requests.

    The response includes:
    - count: Number of points saved
    - statistics: Computed route statistics
    """,
)
async def create_route_points(
    lesson_id: UUID,
    points_data: RoutePointBulkCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Bulk create route points for a lesson.

    Args:
        lesson_id: UUID of the lesson.
        points_data: List of points to create.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        dict: Count and computed statistics.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Verify lesson ownership
    lesson = await verify_lesson_ownership(lesson_id, current_user.id, db)

    # Create route point objects with segment classification
    new_points = []
    for point in points_data.points:
        # Classify segment based on speed
        segment_type = SegmentType.UNKNOWN.value
        if point.speed_kmh:
            segment_type = classify_segment(point.speed_kmh).value

        new_point = RoutePoint(
            lesson_id=lesson_id,
            timestamp=point.timestamp,
            latitude=point.latitude,
            longitude=point.longitude,
            speed_kmh=point.speed_kmh,
            segment_type=point.segment_type or segment_type,
        )
        new_points.append(new_point)

    # Bulk insert
    db.add_all(new_points)
    await db.commit()

    # Get all points to compute statistics
    result = await db.execute(
        select(RoutePoint)
        .where(RoutePoint.lesson_id == lesson_id)
        .order_by(RoutePoint.timestamp)
    )
    all_points = list(result.scalars().all())

    # Compute statistics
    point_dicts = points_to_dicts(all_points)
    stats = calculate_route_statistics(point_dicts)

    # Update lesson with computed statistics
    lesson.total_distance_km = stats["total_distance_km"]
    lesson.avg_speed_kmh = stats["avg_speed_kmh"]
    lesson.max_speed_kmh = stats["max_speed_kmh"]
    await db.commit()

    return {
        "count": len(new_points),
        "total_points": len(all_points),
        "statistics": stats,
    }


@router.get(
    "",
    response_model=RouteListResponse,
    summary="Get lesson route points",
    description="""
    Retrieve GPS route points for a lesson.

    Supports pagination for large routes. Points are ordered by timestamp.

    Use limit=0 to get statistics without individual points.
    """,
)
async def get_route_points(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
    offset: int = Query(default=0, ge=0, description="Number of points to skip"),
    limit: int = Query(default=1000, ge=0, le=5000, description="Max points to return"),
    include_stats: bool = Query(default=True, description="Include statistics"),
) -> RouteListResponse:
    """
    Get route points for a lesson.

    Args:
        lesson_id: UUID of the lesson.
        current_user: The authenticated user.
        db: Database session.
        offset: Number of points to skip.
        limit: Maximum points to return.
        include_stats: Whether to include computed statistics.

    Returns:
        RouteListResponse: Points, count, and optional statistics.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Verify lesson ownership
    await verify_lesson_ownership(lesson_id, current_user.id, db)

    # Get total count
    count_result = await db.execute(
        select(func.count()).select_from(RoutePoint).where(
            RoutePoint.lesson_id == lesson_id
        )
    )
    total = count_result.scalar() or 0

    # Get points with pagination
    points_query = (
        select(RoutePoint)
        .where(RoutePoint.lesson_id == lesson_id)
        .order_by(RoutePoint.timestamp)
        .offset(offset)
    )

    if limit > 0:
        points_query = points_query.limit(limit)

    result = await db.execute(points_query)
    points = list(result.scalars().all())

    # Compute statistics if requested
    statistics = None
    if include_stats and total > 0:
        # Get all points for statistics (not just paginated ones)
        all_points_result = await db.execute(
            select(RoutePoint)
            .where(RoutePoint.lesson_id == lesson_id)
            .order_by(RoutePoint.timestamp)
        )
        all_points = list(all_points_result.scalars().all())
        point_dicts = points_to_dicts(all_points)
        stats_dict = calculate_route_statistics(point_dicts)

        # Get segment breakdown
        segment_breakdown = classify_route_segments(point_dicts)

        statistics = RouteStatistics(
            total_distance_km=stats_dict["total_distance_km"],
            avg_speed_kmh=stats_dict["avg_speed_kmh"],
            max_speed_kmh=stats_dict["max_speed_kmh"],
            median_speed_kmh=stats_dict["median_speed_kmh"],
            duration_minutes=stats_dict["duration_minutes"],
            point_count=len(all_points),
            segments=segment_breakdown,
        )

    return RouteListResponse(
        points=points,
        total=total,
        statistics=statistics,
        geojson=None,  # Not included by default
    )


@router.get(
    "/stats",
    response_model=RouteStatistics,
    summary="Get route statistics",
    description="""
    Get computed statistics for a lesson's route.

    Includes:
    - Total distance
    - Speed metrics (average, max, median)
    - Duration
    - Segment breakdown (highway vs city)
    """,
)
async def get_route_statistics(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> RouteStatistics:
    """
    Get route statistics for a lesson.

    Args:
        lesson_id: UUID of the lesson.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        RouteStatistics: Computed route metrics.

    Raises:
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Verify lesson ownership
    await verify_lesson_ownership(lesson_id, current_user.id, db)

    # Get all points
    result = await db.execute(
        select(RoutePoint)
        .where(RoutePoint.lesson_id == lesson_id)
        .order_by(RoutePoint.timestamp)
    )
    points = list(result.scalars().all())

    if not points:
        return RouteStatistics(
            total_distance_km=0,
            avg_speed_kmh=0,
            max_speed_kmh=0,
            median_speed_kmh=0,
            duration_minutes=0,
            point_count=0,
            segments={
                "highway": {"count": 0, "percentage": 0, "avg_speed": 0, "total_distance_km": 0},
                "city": {"count": 0, "percentage": 0, "avg_speed": 0, "total_distance_km": 0},
                "unknown": {"count": 0, "percentage": 0, "avg_speed": 0, "total_distance_km": 0},
            },
        )

    # Compute statistics
    point_dicts = points_to_dicts(points)
    stats_dict = calculate_route_statistics(point_dicts)
    segment_breakdown = classify_route_segments(point_dicts)

    return RouteStatistics(
        total_distance_km=stats_dict["total_distance_km"],
        avg_speed_kmh=stats_dict["avg_speed_kmh"],
        max_speed_kmh=stats_dict["max_speed_kmh"],
        median_speed_kmh=stats_dict["median_speed_kmh"],
        duration_minutes=stats_dict["duration_minutes"],
        point_count=len(points),
        segments=segment_breakdown,
    )


@router.get(
    "/geojson",
    response_model=RouteGeoJSON,
    summary="Get route as GeoJSON",
    description="""
    Get the route as a GeoJSON LineString feature.

    Useful for displaying the route on a map. The geometry contains
    the coordinates of all points, and properties include route metadata.
    """,
)
async def get_route_geojson(
    lesson_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    db: AsyncSession = Depends(get_db),
) -> RouteGeoJSON:
    """
    Get route as GeoJSON LineString.

    Args:
        lesson_id: UUID of the lesson.
        current_user: The authenticated user.
        db: Database session.

    Returns:
        RouteGeoJSON: GeoJSON Feature with LineString geometry.

    Raises:
        HTTPException: 400 if route has insufficient points.
        HTTPException: 403 if lesson belongs to another user.
        HTTPException: 404 if lesson not found.
    """
    # Verify lesson ownership
    lesson = await verify_lesson_ownership(lesson_id, current_user.id, db)

    # Get all points
    result = await db.execute(
        select(RoutePoint)
        .where(RoutePoint.lesson_id == lesson_id)
        .order_by(RoutePoint.timestamp)
    )
    points = list(result.scalars().all())

    if len(points) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient points to create route (minimum 2 required)",
        )

    # Build coordinates array [lon, lat] for GeoJSON
    coordinates = [
        [float(p.longitude), float(p.latitude)]
        for p in points
    ]

    # Compute statistics for properties
    point_dicts = points_to_dicts(points)
    stats = calculate_route_statistics(point_dicts)

    return RouteGeoJSON(
        type="Feature",
        geometry={
            "type": "LineString",
            "coordinates": coordinates,
        },
        properties={
            "lesson_id": str(lesson_id),
            "point_count": len(points),
            "total_distance_km": stats["total_distance_km"],
            "avg_speed_kmh": stats["avg_speed_kmh"],
            "max_speed_kmh": stats["max_speed_kmh"],
            "duration_minutes": stats["duration_minutes"],
            "start_time": points[0].timestamp.isoformat() if points else None,
            "end_time": points[-1].timestamp.isoformat() if points else None,
        },
    )
