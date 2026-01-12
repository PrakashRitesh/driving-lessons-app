# =============================================================================
# Mistake Model
# =============================================================================
# This module defines models for tracking driving mistakes during lessons.
# It includes the MistakeCategory reference table and the Mistake model
# for recording individual mistake instances.
#
# Tables:
#   - mistake_categories: Reference table for mistake types
#   - mistakes: Individual mistake records
#
# Design Note:
#   The MistakeCategory table allows adding new categories without code changes.
#   Categories can be added via database migration or API endpoint.
# =============================================================================

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Optional, Any

from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship, Mapped

from app.database import Base


# Type checking imports to avoid circular dependencies
if TYPE_CHECKING:
    from app.models.lesson import Lesson


class MistakeCategory(Base):
    """
    SQLAlchemy model representing a category of driving mistakes.

    This is a reference table that defines all possible mistake categories.
    New categories can be added without code changes, making the system
    extensible.

    Attributes:
        id (int): Auto-incremented primary key.
        name (str): Unique identifier for the category (snake_case).
        display_name (str): Human-readable name for UI display.
        description (str): Detailed description of the mistake type.
        is_manual_only (bool): True if only applicable to manual transmission.
        default_severity (int): Suggested default severity (1-5).
        is_active (bool): Whether the category is currently active.
        created_at (datetime): When the category was created.

    Example:
        >>> category = MistakeCategory(
        ...     name="lane_change",
        ...     display_name="Lane Change",
        ...     description="Improper lane changing",
        ...     is_manual_only=False,
        ...     default_severity=3
        ... )
    """

    __tablename__ = "mistake_categories"

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    id: Mapped[int] = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        doc="Auto-incremented primary key"
    )

    # -------------------------------------------------------------------------
    # Category Details
    # -------------------------------------------------------------------------
    name: Mapped[str] = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        doc="Unique identifier for the category (snake_case)"
    )

    display_name: Mapped[str] = Column(
        String(100),
        nullable=False,
        doc="Human-readable name for UI display"
    )

    description: Mapped[Optional[str]] = Column(
        Text,
        nullable=True,
        doc="Detailed description of the mistake type"
    )

    # -------------------------------------------------------------------------
    # Category Attributes
    # -------------------------------------------------------------------------
    is_manual_only: Mapped[bool] = Column(
        Boolean,
        default=False,
        nullable=False,
        doc="True if only applicable to manual transmission vehicles"
    )

    default_severity: Mapped[int] = Column(
        Integer,
        default=3,
        nullable=False,
        doc="Suggested default severity level (1-5)"
    )

    is_active: Mapped[bool] = Column(
        Boolean,
        default=True,
        nullable=False,
        doc="Whether the category is currently active and visible"
    )

    # -------------------------------------------------------------------------
    # Timestamps
    # -------------------------------------------------------------------------
    created_at: Mapped[datetime] = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        doc="Timestamp when this category was created"
    )

    # -------------------------------------------------------------------------
    # Relationships
    # -------------------------------------------------------------------------
    mistakes: Mapped[list["Mistake"]] = relationship(
        "Mistake",
        back_populates="category",
        lazy="dynamic",
        doc="All mistakes with this category"
    )

    # -------------------------------------------------------------------------
    # Methods
    # -------------------------------------------------------------------------
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<MistakeCategory(id={self.id}, name='{self.name}')>"

    def to_dict(self) -> dict:
        """
        Convert the category to a dictionary for API responses.

        Returns:
            dict: Category data as a dictionary.
        """
        return {
            "id": self.id,
            "name": self.name,
            "display_name": self.display_name,
            "description": self.description,
            "is_manual_only": self.is_manual_only,
            "default_severity": self.default_severity,
            "is_active": self.is_active,
        }


class Mistake(Base):
    """
    SQLAlchemy model representing a driving mistake during a lesson.

    Each mistake is associated with a lesson and a category. It includes
    details about the severity, optional description, and location where
    the mistake occurred.

    Attributes:
        id (UUID): Unique identifier for the mistake.
        lesson_id (UUID): Foreign key to the lesson where mistake occurred.
        category_id (int): Foreign key to the mistake category.
        description (str): Optional detailed description of what happened.
        severity (int): Severity level from 1 (minor) to 5 (critical).
        timestamp (datetime): When the mistake occurred during the lesson.
        location (dict): GeoJSON point where the mistake occurred.
        created_at (datetime): When this record was created.

    Relationships:
        lesson: The lesson during which this mistake occurred.
        category: The category of this mistake.

    Example:
        >>> mistake = Mistake(
        ...     lesson_id=lesson.id,
        ...     category_id=3,  # e.g., "following_distance"
        ...     description="Failed to maintain safe distance on highway",
        ...     severity=4,
        ...     timestamp=datetime.now(),
        ...     location={"type": "Point", "coordinates": [-74.0060, 40.7128]}
        ... )
    """

    __tablename__ = "mistakes"

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the mistake"
    )

    # -------------------------------------------------------------------------
    # Foreign Keys
    # -------------------------------------------------------------------------
    lesson_id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        doc="Foreign key to the lesson where this mistake occurred"
    )

    category_id: Mapped[int] = Column(
        Integer,
        ForeignKey("mistake_categories.id"),
        nullable=False,
        index=True,
        doc="Foreign key to the mistake category"
    )

    # -------------------------------------------------------------------------
    # Mistake Details
    # -------------------------------------------------------------------------
    description: Mapped[Optional[str]] = Column(
        Text,
        nullable=True,
        doc="Optional detailed description of what happened"
    )

    severity: Mapped[int] = Column(
        Integer,
        nullable=False,
        default=3,
        doc="Severity level from 1 (minor) to 5 (critical)"
    )

    timestamp: Mapped[Optional[datetime]] = Column(
        DateTime,
        nullable=True,
        doc="When the mistake occurred during the lesson"
    )

    # -------------------------------------------------------------------------
    # Location (stored as GeoJSON)
    # -------------------------------------------------------------------------
    location: Mapped[Optional[dict]] = Column(
        JSONB,
        nullable=True,
        doc="GeoJSON point where the mistake occurred"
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
    lesson: Mapped["Lesson"] = relationship(
        "Lesson",
        back_populates="mistakes",
        doc="The lesson during which this mistake occurred"
    )

    category: Mapped["MistakeCategory"] = relationship(
        "MistakeCategory",
        back_populates="mistakes",
        lazy="joined",
        doc="The category of this mistake"
    )

    # -------------------------------------------------------------------------
    # Methods
    # -------------------------------------------------------------------------
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<Mistake(id={self.id}, lesson_id={self.lesson_id}, severity={self.severity})>"

    def to_dict(self, include_category: bool = True) -> dict:
        """
        Convert the mistake to a dictionary for API responses.

        Args:
            include_category: Whether to include full category details.

        Returns:
            dict: Mistake data as a dictionary.
        """
        data = {
            "id": str(self.id),
            "lesson_id": str(self.lesson_id),
            "category_id": self.category_id,
            "description": self.description,
            "severity": self.severity,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "location": self.location,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

        if include_category and self.category:
            data["category"] = self.category.to_dict()

        return data
