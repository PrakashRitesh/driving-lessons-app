# =============================================================================
# Lesson Schemas
# =============================================================================
# Pydantic schemas for lesson-related API operations including creating,
# updating, and retrieving driving lesson records.
#
# Schemas:
#   - LessonCreate: Create a new lesson
#   - LessonUpdate: Update an existing lesson
#   - LessonResponse: Full lesson data response
#   - LessonListResponse: Paginated list of lessons
# =============================================================================

from datetime import datetime
from typing import Optional, List, Any
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


# =============================================================================
# GeoJSON Helper Schema
# =============================================================================

class GeoJSONPoint(BaseModel):
    """
    Schema for a GeoJSON Point geometry.

    Used for representing location data (start/end locations, mistake locations).

    Attributes:
        type: Must be "Point" for GeoJSON Point geometry.
        coordinates: [longitude, latitude] array.

    Example:
        {
            "type": "Point",
            "coordinates": [-74.0060, 40.7128]
        }
    """
    type: str = Field(
        default="Point",
        pattern="^Point$",
        description="GeoJSON geometry type (must be 'Point')"
    )
    coordinates: List[float] = Field(
        ...,
        min_length=2,
        max_length=3,
        description="[longitude, latitude] or [longitude, latitude, altitude]"
    )

    @field_validator("coordinates")
    @classmethod
    def validate_coordinates(cls, v: List[float]) -> List[float]:
        """Validate that coordinates are within valid ranges."""
        if len(v) < 2:
            raise ValueError("Coordinates must have at least [longitude, latitude]")

        lon, lat = v[0], v[1]

        if not -180 <= lon <= 180:
            raise ValueError("Longitude must be between -180 and 180")
        if not -90 <= lat <= 90:
            raise ValueError("Latitude must be between -90 and 90")

        return v


# =============================================================================
# Lesson CRUD Schemas
# =============================================================================

class LessonBase(BaseModel):
    """
    Base schema with common lesson fields.

    Contains fields shared across create, update, and response schemas.
    """
    instructor_name: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Name of the driving instructor"
    )
    notes: Optional[str] = Field(
        default=None,
        description="Optional notes about the lesson"
    )
    tags: Optional[List[str]] = Field(
        default=None,
        description="Tags for categorizing (e.g., 'highway', 'night')"
    )


class LessonCreate(LessonBase):
    """
    Schema for creating a new lesson.

    Used when starting a new driving lesson session.

    Attributes:
        start_time: When the lesson starts (defaults to now).
        instructor_name: Optional instructor name.
        start_location: Optional starting location (GeoJSON Point).
        notes: Optional notes.
        tags: Optional categorization tags.

    Example:
        {
            "start_time": "2024-01-15T10:00:00",
            "instructor_name": "John Smith",
            "start_location": {
                "type": "Point",
                "coordinates": [-74.0060, 40.7128]
            },
            "tags": ["city", "morning"]
        }
    """
    start_time: Optional[datetime] = Field(
        default=None,
        description="Lesson start time (defaults to current time)"
    )
    start_location: Optional[dict] = Field(
        default=None,
        description="Starting location as GeoJSON Point"
    )

    @field_validator("start_time", mode="before")
    @classmethod
    def set_start_time(cls, v):
        """Default start_time to current time if not provided."""
        return v or datetime.utcnow()


class LessonUpdate(LessonBase):
    """
    Schema for updating an existing lesson.

    All fields are optional - only provided fields will be updated.

    Attributes:
        end_time: When the lesson ended.
        end_location: Ending location (GeoJSON Point).
        instructor_name: Updated instructor name.
        notes: Updated notes.
        tags: Updated tags.
        total_distance_km: Computed total distance.
        avg_speed_kmh: Computed average speed.
        max_speed_kmh: Computed maximum speed.

    Example:
        {
            "end_time": "2024-01-15T11:30:00",
            "end_location": {
                "type": "Point",
                "coordinates": [-73.9851, 40.7589]
            },
            "notes": "Good progress on parallel parking"
        }
    """
    end_time: Optional[datetime] = Field(
        default=None,
        description="Lesson end time"
    )
    end_location: Optional[dict] = Field(
        default=None,
        description="Ending location as GeoJSON Point"
    )
    total_distance_km: Optional[float] = Field(
        default=None,
        ge=0,
        description="Total distance in kilometers"
    )
    avg_speed_kmh: Optional[float] = Field(
        default=None,
        ge=0,
        description="Average speed in km/h"
    )
    max_speed_kmh: Optional[float] = Field(
        default=None,
        ge=0,
        description="Maximum speed in km/h"
    )


class MistakeSummary(BaseModel):
    """
    Brief summary of a mistake for inclusion in lesson response.

    Provides essential mistake info without full details.
    """
    id: UUID
    category_name: Optional[str] = None
    severity: int
    timestamp: Optional[datetime] = None

    model_config = {"from_attributes": True}


class LessonResponse(LessonBase):
    """
    Schema for lesson data in API responses.

    Contains complete lesson information including computed statistics.

    Attributes:
        id: Unique lesson identifier.
        user_id: Owner of the lesson.
        start_time: Lesson start timestamp.
        end_time: Lesson end timestamp (null if active).
        start_location: Starting GeoJSON Point.
        end_location: Ending GeoJSON Point.
        total_distance_km: Total distance driven.
        avg_speed_kmh: Average speed.
        max_speed_kmh: Maximum speed.
        duration_minutes: Calculated duration.
        is_active: Whether lesson is still in progress.
        mistake_count: Number of mistakes recorded.
        mistakes: List of mistake summaries (optional).
        created_at: Record creation timestamp.

    Example:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "660e8400-e29b-41d4-a716-446655440000",
            "start_time": "2024-01-15T10:00:00",
            "end_time": "2024-01-15T11:30:00",
            "total_distance_km": 25.5,
            "avg_speed_kmh": 35.2,
            "duration_minutes": 90.0,
            "is_active": false,
            "mistake_count": 3
        }
    """
    id: UUID = Field(..., description="Unique lesson identifier")
    user_id: UUID = Field(..., description="User who took this lesson")
    start_time: datetime = Field(..., description="Lesson start time")
    end_time: Optional[datetime] = Field(
        default=None,
        description="Lesson end time (null if still active)"
    )
    start_location: Optional[dict] = Field(
        default=None,
        description="Starting location as GeoJSON"
    )
    end_location: Optional[dict] = Field(
        default=None,
        description="Ending location as GeoJSON"
    )
    total_distance_km: Optional[float] = Field(
        default=None,
        description="Total distance driven in km"
    )
    avg_speed_kmh: Optional[float] = Field(
        default=None,
        description="Average speed in km/h"
    )
    max_speed_kmh: Optional[float] = Field(
        default=None,
        description="Maximum speed in km/h"
    )
    duration_minutes: Optional[float] = Field(
        default=None,
        description="Lesson duration in minutes"
    )
    is_active: bool = Field(
        default=True,
        description="Whether lesson is still in progress"
    )
    mistake_count: int = Field(
        default=0,
        description="Number of mistakes recorded"
    )
    mistakes: Optional[List[Any]] = Field(
        default=None,
        description="List of mistakes (when requested)"
    )
    created_at: datetime = Field(..., description="Record creation timestamp")

    model_config = {"from_attributes": True}


class LessonListResponse(BaseModel):
    """
    Schema for paginated list of lessons.

    Used for listing user's lessons with pagination support.

    Attributes:
        lessons: List of lesson responses.
        total: Total number of lessons.
        page: Current page number.
        page_size: Number of items per page.
        total_pages: Total number of pages.

    Example:
        {
            "lessons": [...],
            "total": 25,
            "page": 1,
            "page_size": 10,
            "total_pages": 3
        }
    """
    lessons: List[LessonResponse] = Field(
        ...,
        description="List of lessons"
    )
    total: int = Field(..., description="Total number of lessons")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Items per page")
    total_pages: int = Field(..., description="Total pages available")
