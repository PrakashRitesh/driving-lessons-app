# =============================================================================
# Insight Schemas
# =============================================================================
# Pydantic schemas for AI-generated insights and readiness scoring.
#
# Schemas:
#   - InsightGenerateRequest: Request to generate new insights
#   - InsightResponse: Complete insight data
#   - ReadinessResponse: Readiness score with details
# =============================================================================

from datetime import date as DateType, datetime
from typing import Optional, List, Any
from uuid import UUID

from pydantic import BaseModel, Field


# =============================================================================
# Insight Request Schemas
# =============================================================================

class InsightGenerateRequest(BaseModel):
    """
    Schema for requesting AI insight generation.

    Used to trigger generation of new insights for a user.

    Attributes:
        period_days: Number of days to analyze (default 30).
        force_regenerate: Whether to regenerate even if recent exists.

    Example:
        {
            "period_days": 30,
            "force_regenerate": false
        }
    """
    period_days: int = Field(
        default=30,
        ge=7,
        le=365,
        description="Number of days to analyze (7-365)"
    )
    force_regenerate: bool = Field(
        default=False,
        description="Force regeneration even if recent insight exists"
    )


# =============================================================================
# Strength/Weakness/Recommendation Schemas
# =============================================================================

class StrengthItem(BaseModel):
    """
    Schema for a strength identified in user's driving.

    Attributes:
        area: Mistake category where user excels.
        note: Explanation of the strength.
        score: Optional numerical score.
    """
    area: str = Field(..., description="Category name (e.g., 'mirror_checks')")
    note: str = Field(..., description="Explanation of strength")
    score: Optional[float] = Field(
        default=None,
        description="Optional score for this area"
    )


class WeaknessItem(BaseModel):
    """
    Schema for a weakness identified in user's driving.

    Attributes:
        area: Mistake category needing improvement.
        note: Explanation of the issue.
        count: Number of occurrences.
        avg_severity: Average severity in this area.
    """
    area: str = Field(..., description="Category name (e.g., 'lane_change')")
    note: str = Field(..., description="Explanation of weakness")
    count: Optional[int] = Field(
        default=None,
        description="Number of mistakes in this area"
    )
    avg_severity: Optional[float] = Field(
        default=None,
        description="Average severity in this area"
    )


class RecommendationItem(BaseModel):
    """
    Schema for a practice recommendation.

    Attributes:
        text: The recommendation text.
        priority: Priority level (high/medium/low).
        related_area: Related mistake category.
    """
    text: str = Field(..., description="Recommendation text")
    priority: str = Field(
        default="medium",
        description="Priority level (high/medium/low)"
    )
    related_area: Optional[str] = Field(
        default=None,
        description="Related mistake category"
    )


# =============================================================================
# Insight Response Schemas
# =============================================================================

class CategoryBreakdown(BaseModel):
    """
    Schema for mistake breakdown by category.

    Attributes:
        category_name: Display name of category.
        count: Number of mistakes.
        percentage: Percentage of total mistakes.
        avg_severity: Average severity.
        trend: Improvement trend (-1, 0, +1).
    """
    category_name: str = Field(..., description="Category display name")
    count: int = Field(..., description="Number of mistakes")
    percentage: float = Field(..., description="Percentage of total")
    avg_severity: float = Field(..., description="Average severity")
    trend: int = Field(
        default=0,
        description="Trend: -1=worsening, 0=stable, 1=improving"
    )


class TrendDataPoint(BaseModel):
    """
    Schema for a data point in trend charts.

    Attributes:
        date: Date of the data point.
        readiness_score: Score on this date.
        lesson_count: Lessons completed.
        mistake_count: Mistakes made.
    """
    date: DateType = Field(..., description="Date of data point")
    readiness_score: int = Field(..., description="Readiness score")
    lesson_count: int = Field(default=0, description="Lessons on this date")
    mistake_count: int = Field(default=0, description="Mistakes on this date")


class InsightResponse(BaseModel):
    """
    Schema for complete insight data in API responses.

    Contains AI-generated analysis and recommendations.

    Attributes:
        id: Unique insight identifier.
        user_id: User this insight is for.
        period_start: Analysis period start.
        period_end: Analysis period end.
        readiness_score: Overall score (0-100).
        readiness_label: Human-readable score label.
        summary_text: AI-generated narrative summary.
        strengths: List of identified strengths.
        weaknesses: List of identified weaknesses.
        recommendations: List of recommendations.
        lesson_count: Lessons analyzed.
        total_mistakes: Total mistakes in period.
        category_breakdown: Mistakes by category.
        trend_data: Historical trend data.
        created_at: When insight was generated.

    Example:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "readiness_score": 72,
            "readiness_label": "Progressing - More practice needed",
            "summary_text": "Your driving has shown improvement...",
            "strengths": [
                {"area": "mirror_checks", "note": "Excellent consistency"}
            ],
            "weaknesses": [
                {"area": "lane_change", "note": "Needs more practice", "count": 5}
            ],
            "recommendations": [
                {"text": "Practice highway lane changes", "priority": "high"}
            ]
        }
    """
    id: UUID = Field(..., description="Unique insight identifier")
    user_id: UUID = Field(..., description="User ID")
    period_start: DateType = Field(..., description="Analysis start date")
    period_end: DateType = Field(..., description="Analysis end date")
    readiness_score: int = Field(..., description="Score from 0-100")
    readiness_label: str = Field(..., description="Human-readable label")
    summary_text: Optional[str] = Field(
        default=None,
        description="AI-generated summary"
    )
    strengths: List[Any] = Field(
        default_factory=list,
        description="Identified strengths"
    )
    weaknesses: List[Any] = Field(
        default_factory=list,
        description="Identified weaknesses"
    )
    recommendations: List[Any] = Field(
        default_factory=list,
        description="Practice recommendations"
    )
    lesson_count: int = Field(default=0, description="Lessons analyzed")
    total_mistakes: int = Field(default=0, description="Total mistakes")
    category_breakdown: Optional[List[CategoryBreakdown]] = Field(
        default=None,
        description="Mistakes by category"
    )
    trend_data: Optional[List[TrendDataPoint]] = Field(
        default=None,
        description="Historical trend data"
    )
    created_at: datetime = Field(..., description="When generated")

    model_config = {"from_attributes": True}


class ReadinessResponse(BaseModel):
    """
    Schema for simple readiness score response.

    Used for quick readiness checks without full insight details.

    Attributes:
        readiness_score: Current score (0-100).
        readiness_label: Human-readable label.
        change_from_previous: Change from last calculation.
        last_updated: When score was last calculated.
        top_weakness: Most critical area to improve.
        top_strength: Strongest area.
        recommendation: Top priority recommendation.

    Example:
        {
            "readiness_score": 72,
            "readiness_label": "Progressing - More practice needed",
            "change_from_previous": 5,
            "top_weakness": "lane_change",
            "top_strength": "mirror_checks",
            "recommendation": "Practice highway lane changes"
        }
    """
    readiness_score: int = Field(..., description="Current score (0-100)")
    readiness_label: str = Field(..., description="Human-readable label")
    change_from_previous: Optional[int] = Field(
        default=None,
        description="Change from last calculation (+/-)"
    )
    last_updated: Optional[datetime] = Field(
        default=None,
        description="When score was last calculated"
    )
    top_weakness: Optional[str] = Field(
        default=None,
        description="Most critical area to improve"
    )
    top_strength: Optional[str] = Field(
        default=None,
        description="Strongest performance area"
    )
    recommendation: Optional[str] = Field(
        default=None,
        description="Top priority recommendation"
    )


class InsightListResponse(BaseModel):
    """
    Schema for list of insights.

    Attributes:
        insights: List of insight responses.
        total: Total number of insights.
    """
    insights: List[InsightResponse] = Field(..., description="List of insights")
    total: int = Field(..., description="Total count")
