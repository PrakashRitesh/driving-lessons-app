# =============================================================================
# Services Package
# =============================================================================
# This package contains the business logic layer of the application.
# Services encapsulate complex operations and are called by routers.
#
# Services:
#   - auth_service: Authentication and user management
#   - lesson_service: Lesson management operations
#   - insight_service: Insight generation and aggregation
#   - readiness_service: Readiness score calculation
#   - ai_service: Google Gemini AI integration
#
# Design Pattern:
#   Services are stateless classes with methods that accept database
#   sessions and perform operations. They can be used as dependencies
#   in FastAPI routes.
# =============================================================================

from app.services.readiness_service import ReadinessService
from app.services.ai_service import AIService

__all__ = [
    "ReadinessService",
    "AIService",
]
