# =============================================================================
# Database Models Package
# =============================================================================
# This package contains SQLAlchemy ORM models for all database tables.
# Each model represents a table in the PostgreSQL database and defines
# the schema, relationships, and constraints.
#
# Models:
#   - User: User accounts with authentication info
#   - Lesson: Driving lesson sessions
#   - Mistake: Driving mistakes recorded during lessons
#   - MistakeCategory: Reference table for mistake types
#   - RoutePoint: GPS tracking points during lessons
#   - Insight: AI-generated insights and readiness scores
#   - InstructorFeedback: Feedback from driving instructors (future)
#
# Usage:
#   from app.models import User, Lesson, Mistake
#
#   user = User(name="John", email="john@example.com", ...)
# =============================================================================

from app.models.user import User
from app.models.lesson import Lesson
from app.models.mistake import Mistake, MistakeCategory
from app.models.route_point import RoutePoint
from app.models.insight import Insight

__all__ = [
    "User",
    "Lesson",
    "Mistake",
    "MistakeCategory",
    "RoutePoint",
    "Insight",
]
