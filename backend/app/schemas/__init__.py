# =============================================================================
# Pydantic Schemas Package
# =============================================================================
# This package contains Pydantic models for request/response validation.
# Schemas define the structure, types, and validation rules for API data.
#
# Naming Convention:
#   - {Model}Create: Request schema for creating new records
#   - {Model}Update: Request schema for updating records
#   - {Model}Response: Response schema for returning data
#   - {Model}InDB: Internal schema matching database structure
#
# Usage:
#   from app.schemas import UserCreate, UserResponse, TokenResponse
#
#   @router.post("/signup", response_model=UserResponse)
#   async def signup(user: UserCreate):
#       ...
# =============================================================================

from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserInDB,
    Token,
    TokenData,
    LoginRequest,
)
from app.schemas.lesson import (
    LessonCreate,
    LessonUpdate,
    LessonResponse,
    LessonListResponse,
)
from app.schemas.mistake import (
    MistakeCreate,
    MistakeUpdate,
    MistakeResponse,
    MistakeCategoryResponse,
)
from app.schemas.route_point import (
    RoutePointCreate,
    RoutePointBulkCreate,
    RoutePointResponse,
    RouteStatistics,
)
from app.schemas.insight import (
    InsightResponse,
    InsightGenerateRequest,
    ReadinessResponse,
)

__all__ = [
    # User schemas
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserInDB",
    "Token",
    "TokenData",
    "LoginRequest",
    # Lesson schemas
    "LessonCreate",
    "LessonUpdate",
    "LessonResponse",
    "LessonListResponse",
    # Mistake schemas
    "MistakeCreate",
    "MistakeUpdate",
    "MistakeResponse",
    "MistakeCategoryResponse",
    # Route point schemas
    "RoutePointCreate",
    "RoutePointBulkCreate",
    "RoutePointResponse",
    "RouteStatistics",
    # Insight schemas
    "InsightResponse",
    "InsightGenerateRequest",
    "ReadinessResponse",
]
