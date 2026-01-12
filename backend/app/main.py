# =============================================================================
# Main FastAPI Application
# =============================================================================
# This is the entry point for the Driving Lessons API backend.
# It configures the FastAPI application, middleware, routers, and
# startup/shutdown events.
#
# To run the server:
#   uvicorn app.main:app --reload
#
# API Documentation:
#   - Swagger UI: http://localhost:8000/docs
#   - ReDoc: http://localhost:8000/redoc
# =============================================================================

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.config import settings
from app.database import init_db, close_db
from app.routers.auth import router as auth_router, me_router
from app.routers.users import router as users_router
from app.routers.lessons import router as lessons_router
from app.routers.mistakes import router as mistakes_router
from app.routers.route_points import router as route_points_router
from app.routers.insights import router as insights_router


# =============================================================================
# Logging Configuration
# =============================================================================

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# =============================================================================
# Application Lifespan Management
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application startup and shutdown events.

    This context manager handles:
    - Database table creation on startup
    - Database connection cleanup on shutdown
    - Any other initialization/cleanup needed

    Usage:
        The lifespan is passed to FastAPI constructor and automatically
        executed at the appropriate times.
    """
    # Startup
    logger.info("Starting application...")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug mode: {settings.DEBUG}")

    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    yield  # Application runs here

    # Shutdown
    logger.info("Shutting down application...")
    await close_db()
    logger.info("Database connections closed")


# =============================================================================
# FastAPI Application
# =============================================================================

app = FastAPI(
    title="Driving Lessons API",
    description="""
    ## Driving Lessons Mobile App Backend

    This API powers the driving lessons mobile app, providing endpoints for:

    - **Authentication**: User signup, login, and session management
    - **Lessons**: Create, manage, and track driving lessons
    - **Mistakes**: Log and categorize driving mistakes
    - **Route Tracking**: GPS route recording and analysis
    - **Insights**: AI-powered performance analysis and readiness scoring

    ### Authentication

    Most endpoints require authentication. Use the `/api/auth/login` endpoint
    to obtain a JWT token, then include it in the `Authorization` header:

    ```
    Authorization: Bearer <your-token>
    ```

    ### Getting Started

    1. Create an account: `POST /api/auth/signup`
    2. Login to get token: `POST /api/auth/login`
    3. Create a lesson: `POST /api/lessons`
    4. Log mistakes: `POST /api/lessons/{id}/mistakes`
    5. Get insights: `POST /api/insights/generate`
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# =============================================================================
# CORS Middleware
# =============================================================================

# Allow all origins in development for easier testing
cors_origins = ["*"] if settings.DEBUG else settings.cors_origins_list

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# Exception Handlers
# =============================================================================

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    """
    Custom handler for validation errors.

    Provides more detailed error messages for debugging.
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": errors,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Catch-all handler for unexpected errors.

    In production, this logs the error but returns a generic message.
    In development, it includes the error details.
    """
    logger.error(f"Unexpected error: {exc}", exc_info=True)

    if settings.DEBUG:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": str(exc),
                "type": type(exc).__name__,
            },
        )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"},
    )


# =============================================================================
# Include Routers
# =============================================================================

# Authentication
app.include_router(auth_router)
app.include_router(me_router)

# User management
app.include_router(users_router)

# Lessons
app.include_router(lessons_router)

# Mistakes
app.include_router(mistakes_router)

# Route points
app.include_router(route_points_router)

# Insights
app.include_router(insights_router)


# =============================================================================
# Health Check Endpoint
# =============================================================================

@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    description="Check if the API is running and healthy.",
)
async def health_check():
    """
    Health check endpoint.

    Returns the API status and version. Can be used for:
    - Load balancer health checks
    - Kubernetes liveness probes
    - Monitoring systems
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
    }


@app.get(
    "/",
    tags=["Health"],
    summary="Root endpoint",
    description="Welcome message and API info.",
)
async def root():
    """
    Root endpoint with welcome message.

    Provides basic API information and links to documentation.
    """
    return {
        "message": "Welcome to the Driving Lessons API",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
    }


# =============================================================================
# Run with Uvicorn (for development)
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
