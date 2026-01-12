# =============================================================================
# Insight Model
# =============================================================================
# This module defines the Insight model for storing AI-generated insights
# and readiness scores for driving students. Insights are generated
# periodically based on lesson history and mistake patterns.
#
# Table: insights
# Relationships:
#   - Many-to-One with User (many insights belong to one user)
#
# Design Note:
#   Insights include both AI-generated text summaries and structured data
#   (strengths, weaknesses, recommendations) for flexible UI rendering.
# =============================================================================

import uuid
from datetime import datetime, date
from typing import TYPE_CHECKING, Optional, List, Any

from sqlalchemy import Column, Date, DateTime, Text, Integer, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship, Mapped

from app.database import Base


# Type checking imports to avoid circular dependencies
if TYPE_CHECKING:
    from app.models.user import User


class Insight(Base):
    """
    SQLAlchemy model representing AI-generated insights for a user.

    Insights are generated based on a user's lesson history over a specific
    time period. They include a readiness score, identified strengths and
    weaknesses, personalized recommendations, and an AI-generated summary.

    Attributes:
        id (UUID): Unique identifier for the insight.
        user_id (UUID): Foreign key to the user.
        period_start (date): Start date of the analysis period.
        period_end (date): End date of the analysis period.
        summary_text (str): AI-generated narrative summary.
        strengths (list): List of identified strengths.
        weaknesses (list): List of identified weaknesses.
        recommendations (list): List of practice recommendations.
        readiness_score (int): Overall readiness score (0-100).
        lesson_count (int): Number of lessons analyzed.
        total_mistakes (int): Total mistakes in the period.
        created_at (datetime): When this insight was generated.

    Relationships:
        user: The user this insight is for.

    Example:
        >>> insight = Insight(
        ...     user_id=user.id,
        ...     period_start=date(2024, 1, 1),
        ...     period_end=date(2024, 1, 15),
        ...     readiness_score=75,
        ...     strengths=[{"area": "mirror_checks", "note": "Excellent consistency"}],
        ...     weaknesses=[{"area": "lane_change", "note": "Needs improvement"}],
        ...     recommendations=["Practice highway lane changes"],
        ...     summary_text="Overall good progress with room for improvement..."
        ... )
    """

    __tablename__ = "insights"

    # -------------------------------------------------------------------------
    # Table-Level Configuration
    # -------------------------------------------------------------------------
    __table_args__ = (
        # Index for efficient user insights queries
        Index('idx_insights_user_period', 'user_id', 'period_end'),
    )

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        doc="Unique identifier for the insight"
    )

    # -------------------------------------------------------------------------
    # Foreign Keys
    # -------------------------------------------------------------------------
    user_id: Mapped[uuid.UUID] = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        doc="Foreign key to the user"
    )

    # -------------------------------------------------------------------------
    # Analysis Period
    # -------------------------------------------------------------------------
    period_start: Mapped[date] = Column(
        Date,
        nullable=False,
        doc="Start date of the analysis period"
    )

    period_end: Mapped[date] = Column(
        Date,
        nullable=False,
        doc="End date of the analysis period"
    )

    # -------------------------------------------------------------------------
    # AI-Generated Content
    # -------------------------------------------------------------------------
    summary_text: Mapped[Optional[str]] = Column(
        Text,
        nullable=True,
        doc="AI-generated narrative summary of performance"
    )

    strengths: Mapped[Optional[List[Any]]] = Column(
        JSONB,
        nullable=True,
        default=list,
        doc="List of identified strengths with details"
    )

    weaknesses: Mapped[Optional[List[Any]]] = Column(
        JSONB,
        nullable=True,
        default=list,
        doc="List of identified weaknesses with details"
    )

    recommendations: Mapped[Optional[List[str]]] = Column(
        JSONB,
        nullable=True,
        default=list,
        doc="List of practice recommendations"
    )

    # -------------------------------------------------------------------------
    # Scores and Metrics
    # -------------------------------------------------------------------------
    readiness_score: Mapped[int] = Column(
        Integer,
        nullable=False,
        default=0,
        doc="Overall readiness score from 0 to 100"
    )

    lesson_count: Mapped[int] = Column(
        Integer,
        nullable=True,
        default=0,
        doc="Number of lessons analyzed in this period"
    )

    total_mistakes: Mapped[int] = Column(
        Integer,
        nullable=True,
        default=0,
        doc="Total number of mistakes in this period"
    )

    # -------------------------------------------------------------------------
    # Detailed Statistics (stored as JSON for flexibility)
    # -------------------------------------------------------------------------
    category_breakdown: Mapped[Optional[dict]] = Column(
        JSONB,
        nullable=True,
        doc="Breakdown of mistakes by category"
    )

    trend_data: Mapped[Optional[dict]] = Column(
        JSONB,
        nullable=True,
        doc="Historical trend data for charts"
    )

    # -------------------------------------------------------------------------
    # Timestamps
    # -------------------------------------------------------------------------
    created_at: Mapped[datetime] = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        doc="Timestamp when this insight was generated"
    )

    # -------------------------------------------------------------------------
    # Relationships
    # -------------------------------------------------------------------------
    user: Mapped["User"] = relationship(
        "User",
        back_populates="insights",
        doc="The user this insight is for"
    )

    # -------------------------------------------------------------------------
    # Methods
    # -------------------------------------------------------------------------
    def __repr__(self) -> str:
        """String representation for debugging."""
        return (
            f"<Insight(id={self.id}, user_id={self.user_id}, "
            f"score={self.readiness_score}, period={self.period_start} to {self.period_end})>"
        )

    def to_dict(self, include_details: bool = True) -> dict:
        """
        Convert the insight to a dictionary for API responses.

        Args:
            include_details: Whether to include detailed breakdowns.

        Returns:
            dict: Insight data as a dictionary.
        """
        data = {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "period_start": self.period_start.isoformat() if self.period_start else None,
            "period_end": self.period_end.isoformat() if self.period_end else None,
            "readiness_score": self.readiness_score,
            "summary_text": self.summary_text,
            "strengths": self.strengths or [],
            "weaknesses": self.weaknesses or [],
            "recommendations": self.recommendations or [],
            "lesson_count": self.lesson_count,
            "total_mistakes": self.total_mistakes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

        if include_details:
            data["category_breakdown"] = self.category_breakdown
            data["trend_data"] = self.trend_data

        return data

    @property
    def readiness_label(self) -> str:
        """
        Get a human-readable label for the readiness score.

        Returns:
            str: Label describing the readiness level.
        """
        if self.readiness_score >= 90:
            return "Excellent - Ready for exam"
        elif self.readiness_score >= 75:
            return "Good - Almost ready"
        elif self.readiness_score >= 60:
            return "Progressing - More practice needed"
        elif self.readiness_score >= 40:
            return "Developing - Focus on weak areas"
        else:
            return "Beginner - Continue practicing"

    @property
    def top_weakness(self) -> Optional[str]:
        """
        Get the most critical weakness area.

        Returns:
            str: Name of the top weakness category, or None.
        """
        if self.weaknesses and len(self.weaknesses) > 0:
            first = self.weaknesses[0]
            if isinstance(first, dict):
                return first.get("area") or first.get("category")
            return str(first)
        return None

    @property
    def top_strength(self) -> Optional[str]:
        """
        Get the strongest performance area.

        Returns:
            str: Name of the top strength category, or None.
        """
        if self.strengths and len(self.strengths) > 0:
            first = self.strengths[0]
            if isinstance(first, dict):
                return first.get("area") or first.get("category")
            return str(first)
        return None
