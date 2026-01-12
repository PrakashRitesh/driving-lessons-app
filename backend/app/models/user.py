# =============================================================================
# User Model
# =============================================================================
# This module defines the User model for storing user account information.
# Users are driving students who log lessons, track mistakes, and receive
# AI-powered insights on their driving performance.
#
# Table: users
# Relationships:
#   - One-to-Many with Lesson (a user has many lessons)
#   - One-to-Many with Insight (a user has many insights)
# =============================================================================

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import Column, String, DateTime, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped

from app.database import Base
from app.utils.constants import LicenseType, ExperienceLevel


# Type checking imports to avoid circular dependencies
if TYPE_CHECKING:
    from app.models.lesson import Lesson
    from app.models.insight import Insight


class User(Base):
    """
    SQLAlchemy model representing a user (driving student) in the system.

    This model stores user account information including authentication
    credentials, profile details, and preferences. Users can log driving
    lessons, track mistakes, and receive personalized insights.

    Attributes:
        id (UUID): Unique identifier for the user.
        name (str): User's full name.
        email (str): User's email address (unique, used for login).
        password_hash (str): BCrypt hashed password.
        license_type (LicenseType): Type of license (manual/automatic).
        experience_level (ExperienceLevel): Current experience level.
        created_at (datetime): Timestamp when the account was created.
        updated_at (datetime): Timestamp of last profile update.

    Relationships:
        lessons: List of driving lessons belonging to this user.
        insights: List of generated insights for this user.

    Example:
        >>> user = User(
        ...     name="John Doe",
        ...     email="john@example.com",
        ...     password_hash=get_password_hash("password123"),
        ...     license_type=LicenseType.MANUAL,
        ...     experience_level=ExperienceLevel.BEGINNER
        ... )
    """

    __tablename__ = "users"

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the user"
    )

    # -------------------------------------------------------------------------
    # Profile Information
    # -------------------------------------------------------------------------
    name: Mapped[str] = Column(
        String(100),
        nullable=False,
        doc="User's full name"
    )

    email: Mapped[str] = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        doc="User's email address (used for login)"
    )

    # -------------------------------------------------------------------------
    # Authentication
    # -------------------------------------------------------------------------
    password_hash: Mapped[str] = Column(
        String(255),
        nullable=False,
        doc="BCrypt hashed password (never store plain text!)"
    )

    # -------------------------------------------------------------------------
    # Driving Profile
    # -------------------------------------------------------------------------
    license_type: Mapped[str] = Column(
        SQLEnum(LicenseType, name="license_type_enum", create_constraint=True),
        nullable=True,
        doc="Type of driving license (manual or automatic)"
    )

    experience_level: Mapped[str] = Column(
        SQLEnum(ExperienceLevel, name="experience_level_enum", create_constraint=True),
        nullable=True,
        default=ExperienceLevel.BEGINNER,
        doc="Current experience level of the driver"
    )

    # -------------------------------------------------------------------------
    # Timestamps
    # -------------------------------------------------------------------------
    created_at: Mapped[datetime] = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        doc="Timestamp when the account was created"
    )

    updated_at: Mapped[datetime] = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
        doc="Timestamp of last profile update"
    )

    # -------------------------------------------------------------------------
    # Relationships
    # -------------------------------------------------------------------------
    # One user has many lessons
    lessons: Mapped[List["Lesson"]] = relationship(
        "Lesson",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
        doc="All driving lessons belonging to this user"
    )

    # One user has many insights
    insights: Mapped[List["Insight"]] = relationship(
        "Insight",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="dynamic",
        doc="All generated insights for this user"
    )

    # -------------------------------------------------------------------------
    # Methods
    # -------------------------------------------------------------------------
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<User(id={self.id}, email='{self.email}', name='{self.name}')>"

    def to_dict(self) -> dict:
        """
        Convert the user to a dictionary (excluding sensitive data).

        Returns:
            dict: User data safe for API responses.
        """
        return {
            "id": str(self.id),
            "name": self.name,
            "email": self.email,
            "license_type": self.license_type.value if self.license_type else None,
            "experience_level": self.experience_level.value if self.experience_level else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
