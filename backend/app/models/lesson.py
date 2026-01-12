# =============================================================================
# Lesson Model
# =============================================================================
# This module defines the Lesson model for storing driving lesson sessions.
# A lesson represents a single driving practice session, including the route,
# duration, instructor information, and associated metadata.
#
# Table: lessons
# Relationships:
#   - Many-to-One with User (a lesson belongs to one user)
#   - One-to-Many with Mistake (a lesson has many mistakes)
#   - One-to-Many with RoutePoint (a lesson has many GPS points)
# =============================================================================

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List, Optional, Any

from sqlalchemy import Column, String, DateTime, Text, Numeric, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship, Mapped

from app.database import Base


# Type checking imports to avoid circular dependencies
if TYPE_CHECKING:
    from app.models.user import User
    from app.models.mistake import Mistake
    from app.models.route_point import RoutePoint


class Lesson(Base):
    """
    SQLAlchemy model representing a driving lesson session.

    A lesson captures a complete driving practice session including start/end
    times, locations, instructor information, and computed statistics from
    GPS tracking. Each lesson can have multiple associated mistakes and
    route points.

    Attributes:
        id (UUID): Unique identifier for the lesson.
        user_id (UUID): Foreign key to the user who took this lesson.
        instructor_name (str): Optional name of the driving instructor.
        start_time (datetime): When the lesson started.
        end_time (datetime): When the lesson ended (optional until completed).
        start_location (dict): GeoJSON point of the starting location.
        end_location (dict): GeoJSON point of the ending location.
        notes (str): Optional notes about the lesson.
        tags (list): Tags for categorizing (e.g., 'highway', 'night').
        total_distance_km (float): Total distance driven (computed).
        avg_speed_kmh (float): Average speed (computed).
        max_speed_kmh (float): Maximum speed reached (computed).
        created_at (datetime): Timestamp when record was created.

    Relationships:
        user: The user who took this lesson.
        mistakes: List of mistakes made during this lesson.
        route_points: List of GPS tracking points.

    Example:
        >>> lesson = Lesson(
        ...     user_id=user.id,
        ...     instructor_name="John Smith",
        ...     start_time=datetime.now(),
        ...     tags=["city", "morning"],
        ...     notes="First lesson focusing on parallel parking"
        ... )
    """

    __tablename__ = "lessons"

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the lesson"
    )

    # -------------------------------------------------------------------------
    # Foreign Keys
    # -------------------------------------------------------------------------
    user_id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        doc="Foreign key to the user who took this lesson"
    )

    # -------------------------------------------------------------------------
    # Lesson Details
    # -------------------------------------------------------------------------
    instructor_name: Mapped[Optional[str]] = Column(
        String(100),
        nullable=True,
        doc="Name of the driving instructor (optional)"
    )

    start_time: Mapped[datetime] = Column(
        DateTime,
        nullable=False,
        index=True,
        doc="Timestamp when the lesson started"
    )

    end_time: Mapped[Optional[datetime]] = Column(
        DateTime,
        nullable=True,
        doc="Timestamp when the lesson ended (null if still in progress)"
    )

    # -------------------------------------------------------------------------
    # Location Data (stored as GeoJSON)
    # -------------------------------------------------------------------------
    start_location: Mapped[Optional[dict]] = Column(
        JSONB,
        nullable=True,
        doc="GeoJSON point representing the starting location"
    )

    end_location: Mapped[Optional[dict]] = Column(
        JSONB,
        nullable=True,
        doc="GeoJSON point representing the ending location"
    )

    # -------------------------------------------------------------------------
    # Lesson Metadata
    # -------------------------------------------------------------------------
    notes: Mapped[Optional[str]] = Column(
        Text,
        nullable=True,
        doc="Optional notes or comments about the lesson"
    )

    tags: Mapped[Optional[List[str]]] = Column(
        ARRAY(String(50)),
        nullable=True,
        default=list,
        doc="Tags for categorizing the lesson (e.g., 'highway', 'night', 'rain')"
    )

    # -------------------------------------------------------------------------
    # Computed Statistics (updated after route points are processed)
    # -------------------------------------------------------------------------
    total_distance_km: Mapped[Optional[float]] = Column(
        Numeric(10, 2),
        nullable=True,
        doc="Total distance driven in kilometers"
    )

    avg_speed_kmh: Mapped[Optional[float]] = Column(
        Numeric(5, 2),
        nullable=True,
        doc="Average speed during the lesson in km/h"
    )

    max_speed_kmh: Mapped[Optional[float]] = Column(
        Numeric(5, 2),
        nullable=True,
        doc="Maximum speed reached during the lesson in km/h"
    )

    # -------------------------------------------------------------------------
    # Timestamps
    # -------------------------------------------------------------------------
    created_at: Mapped[datetime] = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        doc="Timestamp when this record was created"
    )

    # -------------------------------------------------------------------------
    # Relationships
    # -------------------------------------------------------------------------
    # Many lessons belong to one user
    user: Mapped["User"] = relationship(
        "User",
        back_populates="lessons",
        doc="The user who took this lesson"
    )

    # One lesson has many mistakes
    mistakes: Mapped[List["Mistake"]] = relationship(
        "Mistake",
        back_populates="lesson",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="All mistakes recorded during this lesson"
    )

    # One lesson has many route points
    route_points: Mapped[List["RoutePoint"]] = relationship(
        "RoutePoint",
        back_populates="lesson",
        cascade="all, delete-orphan",
        lazy="dynamic",
        order_by="RoutePoint.timestamp",
        doc="GPS tracking points recorded during this lesson"
    )

    # -------------------------------------------------------------------------
    # Methods
    # -------------------------------------------------------------------------
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<Lesson(id={self.id}, user_id={self.user_id}, start_time='{self.start_time}')>"

    @property
    def duration_minutes(self) -> Optional[float]:
        """
        Calculate the duration of the lesson in minutes.

        Returns:
            float: Duration in minutes, or None if lesson hasn't ended.
        """
        if self.end_time and self.start_time:
            delta = self.end_time - self.start_time
            return round(delta.total_seconds() / 60, 2)
        return None

    @property
    def is_active(self) -> bool:
        """
        Check if the lesson is still in progress.

        Returns:
            bool: True if the lesson has not ended yet.
        """
        return self.end_time is None

    @property
    def mistake_count(self) -> int:
        """
        Get the number of mistakes recorded in this lesson.

        Returns:
            int: Number of mistakes.
        """
        return len(self.mistakes) if self.mistakes else 0

    def to_dict(self, include_mistakes: bool = False) -> dict:
        """
        Convert the lesson to a dictionary for API responses.

        Args:
            include_mistakes: Whether to include the mistakes list.

        Returns:
            dict: Lesson data as a dictionary.
        """
        data = {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "instructor_name": self.instructor_name,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "start_location": self.start_location,
            "end_location": self.end_location,
            "notes": self.notes,
            "tags": self.tags or [],
            "total_distance_km": float(self.total_distance_km) if self.total_distance_km else None,
            "avg_speed_kmh": float(self.avg_speed_kmh) if self.avg_speed_kmh else None,
            "max_speed_kmh": float(self.max_speed_kmh) if self.max_speed_kmh else None,
            "duration_minutes": self.duration_minutes,
            "is_active": self.is_active,
            "mistake_count": self.mistake_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

        if include_mistakes and self.mistakes:
            data["mistakes"] = [m.to_dict() for m in self.mistakes]

        return data
