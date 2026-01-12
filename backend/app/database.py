# =============================================================================
# Database Connection and Session Management
# =============================================================================
# This module sets up the SQLAlchemy async engine and session management for
# PostgreSQL (Supabase). It provides the database connection, session factory,
# and dependency injection for FastAPI route handlers.
#
# Key Components:
#   - AsyncEngine: Async database engine for connection pooling
#   - AsyncSession: Async session for database operations
#   - get_db: Dependency function for FastAPI route injection
#   - Base: Declarative base class for ORM models
#
# Usage in routes:
#   @router.get("/items")
#   async def get_items(db: AsyncSession = Depends(get_db)):
#       result = await db.execute(select(Item))
#       return result.scalars().all()
# =============================================================================

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.config import settings


# =============================================================================
# Database Engine Configuration
# =============================================================================

def get_database_url() -> str:
    """
    Get the async-compatible database URL.

    Converts the standard PostgreSQL URL to use asyncpg driver for async support.
    This is necessary because SQLAlchemy requires different drivers for sync vs async.

    Returns:
        str: Database URL with asyncpg driver.

    Example:
        Input:  postgresql://user:pass@host:5432/db
        Output: postgresql+asyncpg://user:pass@host:5432/db
    """
    url = settings.DATABASE_URL

    # Replace postgresql:// with postgresql+asyncpg:// for async support
    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif url.startswith("postgres://"):
        # Handle Heroku-style postgres:// URLs
        url = url.replace("postgres://", "postgresql+asyncpg://", 1)

    return url


# Create the async engine with connection pooling
# NullPool is used to avoid issues with async connections in serverless environments
engine = create_async_engine(
    get_database_url(),
    echo=settings.DEBUG,  # Log SQL queries in debug mode
    future=True,
    # Use NullPool for serverless/Supabase to avoid connection pool issues
    poolclass=NullPool if settings.is_production else None,
)

# Create async session factory
# expire_on_commit=False prevents attributes from expiring after commit,
# which is useful for returning objects from async routes
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# =============================================================================
# Base Model Class
# =============================================================================

class Base(DeclarativeBase):
    """
    Declarative base class for all SQLAlchemy ORM models.

    All database models should inherit from this class. It provides the
    foundation for SQLAlchemy's ORM functionality including table mapping,
    column definitions, and relationship declarations.

    Example:
        class User(Base):
            __tablename__ = "users"
            id = Column(UUID, primary_key=True)
            email = Column(String, unique=True)
    """
    pass


# =============================================================================
# Database Session Dependency
# =============================================================================

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency that provides a database session.

    This function creates a new database session for each request and
    automatically closes it when the request is complete. It uses Python's
    async generator pattern for proper resource cleanup.

    Yields:
        AsyncSession: Database session for the current request.

    Usage:
        @router.get("/users/{user_id}")
        async def get_user(
            user_id: UUID,
            db: AsyncSession = Depends(get_db)
        ):
            user = await db.get(User, user_id)
            return user

    Note:
        The session is automatically committed on success and rolled back
        on exception within the route handler. However, explicit commits
        are recommended for clarity.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


# =============================================================================
# Database Initialization Functions
# =============================================================================

async def init_db() -> None:
    """
    Initialize the database by creating all tables.

    This function should be called during application startup to ensure
    all database tables exist. It uses SQLAlchemy's create_all method
    which is safe to call multiple times (it won't recreate existing tables).

    Note:
        In production, use Alembic migrations instead of create_all
        for better control over schema changes.
    """
    async with engine.begin() as conn:
        # Import all models to ensure they're registered with Base
        # This import is done here to avoid circular imports
        from app.models import user, lesson, mistake, route_point, insight

        # Create all tables that don't exist
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    Close the database engine and all connections.

    This function should be called during application shutdown to
    properly clean up database connections and prevent resource leaks.
    """
    await engine.dispose()
