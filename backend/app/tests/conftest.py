# =============================================================================
# Pytest Configuration and Fixtures
# =============================================================================
# Shared fixtures for testing the Driving Lessons API.
# Provides test database setup, client, and authenticated user fixtures.
# =============================================================================

import asyncio
from datetime import datetime, timedelta
from typing import AsyncGenerator, Generator
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models.user import User
from app.models.lesson import Lesson
from app.models.mistake import Mistake, MistakeCategory
from app.utils.security import get_password_hash, create_access_token
from app.utils.constants import LicenseType, ExperienceLevel


# =============================================================================
# Test Database Configuration
# =============================================================================

# Use SQLite for testing (faster, no external dependencies)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """
    Create an event loop for the test session.

    This ensures all async tests share the same event loop,
    which is required for proper async fixture management.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():
    """
    Create a test database engine.

    Uses an in-memory SQLite database for fast, isolated testing.
    StaticPool ensures the same connection is reused.
    """
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Drop all tables after tests
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def test_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """
    Create a test database session.

    Each test gets a fresh session that's rolled back after the test,
    ensuring test isolation.
    """
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with async_session() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def client(test_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an async HTTP test client.

    Overrides the database dependency to use the test database,
    ensuring API tests don't affect the production database.
    """
    async def override_get_db():
        yield test_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


# =============================================================================
# User Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def test_user(test_session: AsyncSession) -> User:
    """
    Create a test user in the database.

    Returns a user that can be used for authentication testing.
    Password is 'testpassword123'.
    """
    user = User(
        id=uuid4(),
        name="Test User",
        email="test@example.com",
        password_hash=get_password_hash("testpassword123"),
        license_type=LicenseType.AUTOMATIC,
        experience_level=ExperienceLevel.BEGINNER,
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_user_token(test_user: User) -> str:
    """
    Create a valid JWT token for the test user.

    This token can be used in the Authorization header
    to make authenticated API requests.
    """
    return create_access_token(data={"sub": str(test_user.id)})


@pytest_asyncio.fixture
async def auth_headers(test_user_token: str) -> dict:
    """
    Create authorization headers for authenticated requests.

    Usage:
        response = await client.get("/api/me", headers=auth_headers)
    """
    return {"Authorization": f"Bearer {test_user_token}"}


# =============================================================================
# Lesson Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def test_lesson(test_session: AsyncSession, test_user: User) -> Lesson:
    """
    Create a test lesson in the database.

    Returns a completed lesson with sample data.
    """
    lesson = Lesson(
        id=uuid4(),
        user_id=test_user.id,
        instructor_name="Test Instructor",
        start_time=datetime.now() - timedelta(hours=2),
        end_time=datetime.now() - timedelta(hours=1),
        notes="Test lesson notes",
        tags=["city", "morning"],
        total_distance_km=25.5,
        avg_speed_kmh=42.0,
        max_speed_kmh=65.0,
        start_location={
            "type": "Point",
            "coordinates": [-74.0060, 40.7128]
        },
        end_location={
            "type": "Point",
            "coordinates": [-74.0160, 40.7228]
        },
    )
    test_session.add(lesson)
    await test_session.commit()
    await test_session.refresh(lesson)
    return lesson


@pytest_asyncio.fixture
async def test_category(test_session: AsyncSession) -> MistakeCategory:
    """
    Create a test mistake category.

    Returns a category that can be used for mistake creation.
    """
    category = MistakeCategory(
        name="test_category",
        display_name="Test Category",
        description="A test mistake category",
        is_manual_only=False,
        default_severity=3,
        is_active=True,
    )
    test_session.add(category)
    await test_session.commit()
    await test_session.refresh(category)
    return category


@pytest_asyncio.fixture
async def test_mistake(
    test_session: AsyncSession,
    test_lesson: Lesson,
    test_category: MistakeCategory,
) -> Mistake:
    """
    Create a test mistake in the database.

    Returns a mistake associated with the test lesson.
    """
    mistake = Mistake(
        id=uuid4(),
        lesson_id=test_lesson.id,
        category_id=test_category.id,
        description="Test mistake description",
        severity=3,
        timestamp=datetime.now() - timedelta(hours=1, minutes=30),
        location={
            "type": "Point",
            "coordinates": [-74.0100, 40.7178]
        },
    )
    test_session.add(mistake)
    await test_session.commit()
    await test_session.refresh(mistake)
    return mistake


# =============================================================================
# Multiple Lessons Fixture (for insights testing)
# =============================================================================

@pytest_asyncio.fixture
async def test_lessons_with_mistakes(
    test_session: AsyncSession,
    test_user: User,
    test_category: MistakeCategory,
) -> list[Lesson]:
    """
    Create multiple lessons with mistakes for insights testing.

    Creates 5 lessons over the past 2 weeks with varying mistakes.
    This is useful for testing readiness scoring and trend analysis.
    """
    lessons = []

    for i in range(5):
        # Create lesson
        lesson = Lesson(
            id=uuid4(),
            user_id=test_user.id,
            instructor_name="Test Instructor",
            start_time=datetime.now() - timedelta(days=i * 3, hours=2),
            end_time=datetime.now() - timedelta(days=i * 3, hours=1),
            notes=f"Lesson {i + 1} notes",
            tags=["city"],
            total_distance_km=20.0 + i * 2,
            avg_speed_kmh=40.0,
            max_speed_kmh=60.0,
        )
        test_session.add(lesson)
        await test_session.flush()

        # Add some mistakes (decreasing over time to simulate improvement)
        num_mistakes = max(1, 5 - i)
        for j in range(num_mistakes):
            mistake = Mistake(
                id=uuid4(),
                lesson_id=lesson.id,
                category_id=test_category.id,
                description=f"Mistake {j + 1} in lesson {i + 1}",
                severity=3,
                timestamp=lesson.start_time + timedelta(minutes=10 * j),
            )
            test_session.add(mistake)

        lessons.append(lesson)

    await test_session.commit()
    return lessons
