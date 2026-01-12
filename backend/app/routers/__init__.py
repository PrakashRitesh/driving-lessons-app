# =============================================================================
# API Routers Package
# =============================================================================
# This package contains FastAPI router modules for all API endpoints.
# Routers are organized by feature/domain and mounted in the main app.
#
# Routers:
#   - auth: Authentication endpoints (signup, login, logout)
#   - users: User profile management
#   - lessons: Driving lesson CRUD
#   - mistakes: Mistake tracking
#   - route_points: GPS tracking data
#   - insights: AI insights and readiness scores
#
# Usage in main.py:
#   from app.routers import auth, users, lessons, mistakes, route_points, insights
#
#   app.include_router(auth.router)
#   app.include_router(users.router)
#   ...
# =============================================================================

from app.routers import auth, users, lessons, mistakes, route_points, insights

__all__ = [
    "auth",
    "users",
    "lessons",
    "mistakes",
    "route_points",
    "insights",
]
