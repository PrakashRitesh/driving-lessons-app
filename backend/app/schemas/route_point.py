# =============================================================================
# Route Point Schemas
# =============================================================================
# Pydantic schemas for GPS route point operations including creating,
# bulk uploading, and retrieving route tracking data.
#
# Schemas:
#   - RoutePointCreate: Create a single route point
#   - RoutePointBulkCreate: Bulk upload multiple points
#   - RoutePointResponse: Route point data response
#   - RouteStatistics: Computed route metrics
# =============================================================================

from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from app.utils.constants import SegmentType


# =============================================================================
# Route Point CRUD Schemas
# =============================================================================

class RoutePointCreate(BaseModel):
    """
    Schema for creating a single GPS route point.

    Used when sending individual location updates during a lesson.

    Attributes:
        timestamp: When this point was recorded.
        latitude: GPS latitude in degrees.
        longitude: GPS longitude in degrees.
        speed_kmh: Speed at this point in km/h.
        segment_type: Optional road segment classification.

    Example:
        {
            "timestamp": "2024-01-15T10:15:30",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "speed_kmh": 45.5,
            "segment_type": "city"
        }
    """
    timestamp: datetime = Field(
        ...,
        description="When this point was recorded"
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="GPS latitude in degrees (-90 to 90)"
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="GPS longitude in degrees (-180 to 180)"
    )
    speed_kmh: Optional[float] = Field(
        default=None,
        ge=0,
        description="Speed at this point in km/h"
    )
    segment_type: Optional[str] = Field(
        default=SegmentType.UNKNOWN.value,
        description="Road segment classification"
    )

    @field_validator("segment_type")
    @classmethod
    def validate_segment_type(cls, v: Optional[str]) -> str:
        """Validate segment type is a valid enum value."""
        if v is None:
            return SegmentType.UNKNOWN.value

        valid_types = [st.value for st in SegmentType]
        if v not in valid_types:
            return SegmentType.UNKNOWN.value
        return v


class RoutePointBulkCreate(BaseModel):
    """
    Schema for bulk uploading multiple GPS route points.

    Used for efficient batch upload of collected GPS data.

    Attributes:
        points: List of route points to create.

    Example:
        {
            "points": [
                {
                    "timestamp": "2024-01-15T10:15:30",
                    "latitude": 40.7128,
                    "longitude": -74.0060,
                    "speed_kmh": 45.5
                },
                {
                    "timestamp": "2024-01-15T10:15:32",
                    "latitude": 40.7130,
                    "longitude": -74.0058,
                    "speed_kmh": 47.0
                }
            ]
        }
    """
    points: List[RoutePointCreate] = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="List of route points to upload (max 1000)"
    )


class RoutePointResponse(BaseModel):
    """
    Schema for route point data in API responses.

    Attributes:
        id: Unique point identifier.
        lesson_id: Associated lesson ID.
        timestamp: When this point was recorded.
        latitude: GPS latitude.
        longitude: GPS longitude.
        speed_kmh: Speed in km/h.
        segment_type: Road classification.

    Example:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "lesson_id": "660e8400-e29b-41d4-a716-446655440000",
            "timestamp": "2024-01-15T10:15:30",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "speed_kmh": 45.5,
            "segment_type": "city"
        }
    """
    id: UUID = Field(..., description="Unique point identifier")
    lesson_id: UUID = Field(..., description="Associated lesson ID")
    timestamp: datetime = Field(..., description="When recorded")
    latitude: float = Field(..., description="GPS latitude")
    longitude: float = Field(..., description="GPS longitude")
    speed_kmh: Optional[float] = Field(default=None, description="Speed in km/h")
    segment_type: Optional[str] = Field(default=None, description="Road classification")

    model_config = {"from_attributes": True}


# =============================================================================
# Route Statistics Schemas
# =============================================================================

class SegmentStatistics(BaseModel):
    """
    Statistics for a specific road segment type.

    Attributes:
        count: Number of points in this segment type.
        percentage: Percentage of total route.
        avg_speed: Average speed in this segment.
        total_distance_km: Distance covered in this segment.
    """
    count: int = Field(..., description="Number of points")
    percentage: float = Field(..., description="Percentage of route")
    avg_speed: float = Field(..., description="Average speed in km/h")
    total_distance_km: float = Field(..., description="Distance in km")


class RouteStatistics(BaseModel):
    """
    Schema for computed route statistics.

    Contains all metrics calculated from GPS route points.

    Attributes:
        total_distance_km: Total route distance.
        avg_speed_kmh: Average speed across route.
        max_speed_kmh: Maximum recorded speed.
        median_speed_kmh: Median speed.
        duration_minutes: Total duration of route.
        point_count: Number of GPS points.
        segments: Statistics by segment type.

    Example:
        {
            "total_distance_km": 25.5,
            "avg_speed_kmh": 45.2,
            "max_speed_kmh": 85.0,
            "median_speed_kmh": 42.0,
            "duration_minutes": 55.3,
            "point_count": 1620,
            "segments": {
                "highway": {
                    "count": 500,
                    "percentage": 30.8,
                    "avg_speed": 82.5,
                    "total_distance_km": 12.0
                },
                "city": {
                    "count": 900,
                    "percentage": 55.5,
                    "avg_speed": 32.0,
                    "total_distance_km": 10.5
                },
                "unknown": {
                    "count": 220,
                    "percentage": 13.7,
                    "avg_speed": 55.0,
                    "total_distance_km": 3.0
                }
            }
        }
    """
    total_distance_km: float = Field(..., description="Total distance in km")
    avg_speed_kmh: float = Field(..., description="Average speed in km/h")
    max_speed_kmh: float = Field(..., description="Maximum speed in km/h")
    median_speed_kmh: float = Field(..., description="Median speed in km/h")
    duration_minutes: float = Field(..., description="Duration in minutes")
    point_count: int = Field(..., description="Number of GPS points")
    segments: dict = Field(..., description="Statistics by segment type")


class RouteGeoJSON(BaseModel):
    """
    Schema for route data as GeoJSON LineString.

    Used for displaying routes on maps.

    Attributes:
        type: Always "Feature".
        geometry: GeoJSON LineString geometry.
        properties: Route metadata.
    """
    type: str = Field(default="Feature", description="GeoJSON type")
    geometry: dict = Field(..., description="LineString geometry")
    properties: dict = Field(default_factory=dict, description="Route metadata")


class RouteListResponse(BaseModel):
    """
    Schema for paginated list of route points.

    Attributes:
        points: List of route points.
        total: Total number of points.
        statistics: Computed route statistics.
        geojson: Optional GeoJSON representation.
    """
    points: List[RoutePointResponse] = Field(..., description="Route points")
    total: int = Field(..., description="Total point count")
    statistics: Optional[RouteStatistics] = Field(
        default=None,
        description="Computed statistics"
    )
    geojson: Optional[RouteGeoJSON] = Field(
        default=None,
        description="GeoJSON representation"
    )
