# =============================================================================
# RoutePoint Model
# =============================================================================
# This module defines the RoutePoint model for storing GPS tracking data
# during driving lessons. Each point represents a location sample with
# timestamp and speed information.
#
# Table: route_points
# Relationships:
#   - Many-to-One with Lesson (many points belong to one lesson)
#
# Performance Note:
#   Route points can be numerous (one per 2 seconds = 1800 points/hour).
#   The table uses appropriate indexing and supports bulk operations.
# =============================================================================

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Column, DateTime, Numeric, String, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped

from app.database import Base
from app.utils.constants import SegmentType


# Type checking imports to avoid circular dependencies
if TYPE_CHECKING:
    from app.models.lesson import Lesson


class RoutePoint(Base):
    """
    SQLAlchemy model representing a GPS tracking point during a lesson.

    Route points are captured during active driving lessons to record the
    route taken. Each point includes position, speed, and is classified
    as highway, city, or unknown based on speed thresholds.

    Attributes:
        id (UUID): Unique identifier for the route point.
        lesson_id (UUID): Foreign key to the associated lesson.
        timestamp (datetime): When this point was recorded.
        latitude (float): GPS latitude in degrees.
        longitude (float): GPS longitude in degrees.
        speed_kmh (float): Speed at this point in km/h.
        segment_type (str): Classification (highway/city/unknown).
        created_at (datetime): When this record was created.

    Relationships:
        lesson: The lesson this point belongs to.

    Indexing:
        - Composite index on (lesson_id, timestamp) for efficient queries.

    Example:
        >>> point = RoutePoint(
        ...     lesson_id=lesson.id,
        ...     timestamp=datetime.now(),
        ...     latitude=40.7128,
        ...     longitude=-74.0060,
        ...     speed_kmh=45.5,
        ...     segment_type=SegmentType.CITY
        ... )
    """

    __tablename__ = "route_points"

    # -------------------------------------------------------------------------
    # Table-Level Configuration
    # -------------------------------------------------------------------------
    __table_args__ = (
        # Composite index for efficient lesson route queries
        Index('idx_route_points_lesson_timestamp', 'lesson_id', 'timestamp'),
    )

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the route point"
    )

    # -------------------------------------------------------------------------
    # Foreign Keys
    # -------------------------------------------------------------------------
    lesson_id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        doc="Foreign key to the associated lesson"
    )

    # -------------------------------------------------------------------------
    # GPS Data
    # -------------------------------------------------------------------------
    timestamp: Mapped[datetime] = Column(
        DateTime,
        nullable=False,
        doc="When this point was recorded"
    )

    latitude: Mapped[float] = Column(
        Numeric(10, 8),
        nullable=False,
        doc="GPS latitude in degrees (-90 to 90)"
    )

    longitude: Mapped[float] = Column(
        Numeric(11, 8),
        nullable=False,
        doc="GPS longitude in degrees (-180 to 180)"
    )

    # -------------------------------------------------------------------------
    # Speed and Classification
    # -------------------------------------------------------------------------
    speed_kmh: Mapped[Optional[float]] = Column(
        Numeric(5, 2),
        nullable=True,
        doc="Speed at this point in kilometers per hour"
    )

    segment_type: Mapped[Optional[str]] = Column(
        String(20),
        nullable=True,
        default=SegmentType.UNKNOWN.value,
        doc="Road segment classification (highway/city/unknown)"
    )

    # -------------------------------------------------------------------------
    # Timestamps
    # -------------------------------------------------------------------------
    created_at: Mapped[datetime] = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        doc="Timestamp when this record was created in the database"
    )

    # -------------------------------------------------------------------------
    # Relationships
    # -------------------------------------------------------------------------
    lesson: Mapped["Lesson"] = relationship(
        "Lesson",
        back_populates="route_points",
        doc="The lesson this point belongs to"
    )

    # -------------------------------------------------------------------------
    # Methods
    # -------------------------------------------------------------------------
    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"<RoutePoint(id={self.id}, "
            f"lat={self.latitude}, lon={self.longitude}, "
            f"speed={self.speed_kmh})>"
        )

    def to_dict(self) -> dict:
        """
        Convert the route point to a dictionary for API responses.

        Returns:
            dict: Route point data as a dictionary.
        """
        return {
            "id": str(self.id),
            "lesson_id": str(self.lesson_id),
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "latitude": float(self.latitude) if self.latitude else None,
            "longitude": float(self.longitude) if self.longitude else None,
            "speed_kmh": float(self.speed_kmh) if self.speed_kmh else None,
            "segment_type": self.segment_type,
        }

    def to_geojson_point(self) -> dict:
        """
        Convert the route point to a GeoJSON Point feature.

        Returns:
            dict: GeoJSON Feature with Point geometry.
        """
        return {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [
                    float(self.longitude),
                    float(self.latitude)
                ]
            },
            "properties": {
                "id": str(self.id),
                "timestamp": self.timestamp.isoformat() if self.timestamp else None,
                "speed_kmh": float(self.speed_kmh) if self.speed_kmh else None,
                "segment_type": self.segment_type,
            }
        }

    @classmethod
    def from_dict(cls, data: dict, lesson_id: uuid.UUID) -> "RoutePoint":
        """
        Create a RoutePoint instance from a dictionary.

        This is useful for bulk creating route points from API requests.

        Args:
            data: Dictionary with point data.
            lesson_id: The lesson this point belongs to.

        Returns:
            RoutePoint: New instance (not yet added to session).

        Example:
            >>> data = {
            ...     "timestamp": "2024-01-15T10:30:00Z",
            ...     "latitude": 40.7128,
            ...     "longitude": -74.0060,
            ...     "speed_kmh": 45.5
            ... }
            >>> point = RoutePoint.from_dict(data, lesson_id)
        """
        # Parse timestamp if it's a string
        timestamp = data.get("timestamp")
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))

        return cls(
            lesson_id=lesson_id,
            timestamp=timestamp,
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            speed_kmh=data.get("speed_kmh"),
            segment_type=data.get("segment_type", SegmentType.UNKNOWN.value),
        )
