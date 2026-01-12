# =============================================================================
# Mistake Schemas
# =============================================================================
# Pydantic schemas for mistake-related API operations including creating,
# updating, and retrieving driving mistakes and categories.
#
# Schemas:
#   - MistakeCreate: Create a new mistake record
#   - MistakeUpdate: Update an existing mistake
#   - MistakeResponse: Full mistake data response
#   - MistakeCategoryResponse: Mistake category data
# =============================================================================

from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


# =============================================================================
# Mistake Category Schema
# =============================================================================

class MistakeCategoryResponse(BaseModel):
    """
    Schema for mistake category data in API responses.

    Represents a type of driving mistake that can be recorded.

    Attributes:
        id: Unique category identifier.
        name: Category slug (snake_case).
        display_name: Human-readable name.
        description: Detailed description.
        is_manual_only: True if only for manual transmission.
        default_severity: Suggested severity level (1-5).
        is_active: Whether category is currently active.

    Example:
        {
            "id": 1,
            "name": "lane_change",
            "display_name": "Lane Change",
            "description": "Improper lane changing",
            "is_manual_only": false,
            "default_severity": 3,
            "is_active": true
        }
    """
    id: int = Field(..., description="Unique category identifier")
    name: str = Field(..., description="Category slug (snake_case)")
    display_name: str = Field(..., description="Human-readable name")
    description: Optional[str] = Field(
        default=None,
        description="Detailed description of the mistake type"
    )
    is_manual_only: bool = Field(
        default=False,
        description="True if only applicable to manual transmission"
    )
    default_severity: int = Field(
        default=3,
        ge=1,
        le=5,
        description="Suggested severity level (1-5)"
    )
    is_active: bool = Field(
        default=True,
        description="Whether category is currently active"
    )

    model_config = {"from_attributes": True}


# =============================================================================
# Mistake CRUD Schemas
# =============================================================================

class MistakeBase(BaseModel):
    """
    Base schema with common mistake fields.

    Contains fields shared across create, update, and response schemas.
    """
    description: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Optional description of what happened"
    )
    severity: int = Field(
        default=3,
        ge=1,
        le=5,
        description="Severity level from 1 (minor) to 5 (critical)"
    )


class MistakeCreate(MistakeBase):
    """
    Schema for creating a new mistake record.

    Used when logging a mistake during or after a lesson.

    Attributes:
        category_id: ID of the mistake category.
        description: Optional description of what happened.
        severity: Severity level (1-5).
        timestamp: When the mistake occurred.
        location: GeoJSON Point where it occurred.

    Example:
        {
            "category_id": 3,
            "description": "Failed to check blind spot before lane change",
            "severity": 4,
            "timestamp": "2024-01-15T10:25:00",
            "location": {
                "type": "Point",
                "coordinates": [-74.0060, 40.7128]
            }
        }
    """
    category_id: int = Field(
        ...,
        description="ID of the mistake category"
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="When the mistake occurred (defaults to now)"
    )
    location: Optional[dict] = Field(
        default=None,
        description="GeoJSON Point where the mistake occurred"
    )

    @field_validator("timestamp", mode="before")
    @classmethod
    def set_timestamp(cls, v):
        """Default timestamp to current time if not provided."""
        return v or datetime.utcnow()


class MistakeUpdate(MistakeBase):
    """
    Schema for updating an existing mistake.

    All fields are optional - only provided fields will be updated.

    Attributes:
        category_id: Updated category ID.
        description: Updated description.
        severity: Updated severity level.
        timestamp: Updated timestamp.
        location: Updated location.

    Example:
        {
            "severity": 3,
            "description": "Corrected: minor issue only"
        }
    """
    category_id: Optional[int] = Field(
        default=None,
        description="Updated category ID"
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="Updated timestamp"
    )
    location: Optional[dict] = Field(
        default=None,
        description="Updated GeoJSON Point location"
    )


class MistakeResponse(MistakeBase):
    """
    Schema for mistake data in API responses.

    Contains complete mistake information including category details.

    Attributes:
        id: Unique mistake identifier.
        lesson_id: Associated lesson ID.
        category_id: Mistake category ID.
        category: Full category details (optional).
        description: Description of what happened.
        severity: Severity level (1-5).
        timestamp: When it occurred.
        location: GeoJSON Point location.
        created_at: Record creation timestamp.

    Example:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "lesson_id": "660e8400-e29b-41d4-a716-446655440000",
            "category_id": 3,
            "category": {
                "id": 3,
                "name": "lane_change",
                "display_name": "Lane Change"
            },
            "severity": 4,
            "timestamp": "2024-01-15T10:25:00",
            "created_at": "2024-01-15T10:30:00"
        }
    """
    id: UUID = Field(..., description="Unique mistake identifier")
    lesson_id: UUID = Field(..., description="Associated lesson ID")
    category_id: int = Field(..., description="Mistake category ID")
    category: Optional[MistakeCategoryResponse] = Field(
        default=None,
        description="Full category details"
    )
    timestamp: Optional[datetime] = Field(
        default=None,
        description="When the mistake occurred"
    )
    location: Optional[dict] = Field(
        default=None,
        description="GeoJSON Point where it occurred"
    )
    created_at: datetime = Field(..., description="Record creation timestamp")

    model_config = {"from_attributes": True}


# =============================================================================
# Aggregation Schemas
# =============================================================================

class MistakeCategoryCount(BaseModel):
    """
    Schema for mistake count by category.

    Used in aggregation responses for insights.

    Attributes:
        category_id: Mistake category ID.
        category_name: Category display name.
        count: Number of mistakes in this category.
        avg_severity: Average severity in this category.
    """
    category_id: int = Field(..., description="Mistake category ID")
    category_name: str = Field(..., description="Category display name")
    count: int = Field(..., description="Number of mistakes")
    avg_severity: float = Field(..., description="Average severity")


class MistakeAggregation(BaseModel):
    """
    Schema for aggregated mistake statistics.

    Used for generating insights and readiness scores.

    Attributes:
        total_count: Total number of mistakes.
        by_category: Breakdown by category.
        by_severity: Breakdown by severity level.
        most_common: Most frequently occurring category.
        most_severe: Category with highest average severity.
    """
    total_count: int = Field(..., description="Total mistake count")
    by_category: List[MistakeCategoryCount] = Field(
        ...,
        description="Mistakes grouped by category"
    )
    by_severity: dict = Field(
        ...,
        description="Count for each severity level"
    )
    most_common: Optional[str] = Field(
        default=None,
        description="Most frequent mistake category"
    )
    most_severe: Optional[str] = Field(
        default=None,
        description="Category with highest avg severity"
    )
