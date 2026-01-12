#!/usr/bin/env python3
# =============================================================================
# Database Seed Script
# =============================================================================
# This script populates the database with sample data for testing and demo.
#
# Usage:
#   cd backend
#   python ../scripts/seed_db.py
#
# This will create:
#   - Default mistake categories
#   - A demo user account
#   - Sample lessons with mistakes
#   - Sample route points
#   - Sample insights
# =============================================================================

import asyncio
import os
import sys
from datetime import datetime, timedelta
from uuid import uuid4
import random

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text

# Import models
from app.database import Base, get_database_url
from app.models.user import User
from app.models.lesson import Lesson
from app.models.mistake import Mistake, MistakeCategory
from app.models.route_point import RoutePoint
from app.models.insight import Insight
from app.utils.security import get_password_hash
from app.utils.constants import (
    MISTAKE_CATEGORIES,
    LicenseType,
    ExperienceLevel,
    SegmentType,
)


# =============================================================================
# Sample Data
# =============================================================================

DEMO_USER = {
    "name": "Demo User",
    "email": "demo@drivinglessons.com",
    "password": "demo123",
    "license_type": LicenseType.MANUAL,
    "experience_level": ExperienceLevel.INTERMEDIATE,
}

# Sample lessons configuration
SAMPLE_LESSONS = [
    {
        "instructor_name": "John Smith",
        "days_ago": 1,
        "duration_minutes": 60,
        "distance_km": 25.5,
        "avg_speed": 42.0,
        "max_speed": 85.0,
        "tags": ["city", "morning"],
        "notes": "Focused on parallel parking today. Good progress!",
        "mistake_counts": {"lane_change": 1, "mirror_checks": 1},
    },
    {
        "instructor_name": "John Smith",
        "days_ago": 3,
        "duration_minutes": 75,
        "distance_km": 35.0,
        "avg_speed": 55.0,
        "max_speed": 95.0,
        "tags": ["highway", "afternoon"],
        "notes": "First highway lesson. Need to work on lane changes.",
        "mistake_counts": {"lane_change": 3, "speed_control": 2, "following_distance": 1},
    },
    {
        "instructor_name": "Jane Doe",
        "days_ago": 5,
        "duration_minutes": 45,
        "distance_km": 15.0,
        "avg_speed": 32.0,
        "max_speed": 50.0,
        "tags": ["city", "parking"],
        "notes": "Parking practice session. Improved parallel parking.",
        "mistake_counts": {"parking": 2, "observation": 1},
    },
    {
        "instructor_name": "John Smith",
        "days_ago": 7,
        "duration_minutes": 60,
        "distance_km": 28.0,
        "avg_speed": 45.0,
        "max_speed": 70.0,
        "tags": ["city", "morning", "rain"],
        "notes": "First lesson in rain. Need to improve hazard perception.",
        "mistake_counts": {"hazard_perception": 2, "brake_usage": 2, "speed_control": 1},
    },
    {
        "instructor_name": "Jane Doe",
        "days_ago": 10,
        "duration_minutes": 50,
        "distance_km": 20.0,
        "avg_speed": 38.0,
        "max_speed": 60.0,
        "tags": ["city", "evening"],
        "notes": "Evening driving practice. Good observation skills.",
        "mistake_counts": {"signaling": 1},
    },
]


# =============================================================================
# Seed Functions
# =============================================================================

async def seed_categories(session: AsyncSession) -> dict:
    """Seed mistake categories and return mapping of name to ID."""
    print("Seeding mistake categories...")

    category_map = {}

    for cat_data in MISTAKE_CATEGORIES:
        # Check if exists
        result = await session.execute(
            text("SELECT id FROM mistake_categories WHERE name = :name"),
            {"name": cat_data["name"]}
        )
        existing = result.scalar_one_or_none()

        if existing:
            category_map[cat_data["name"]] = existing
            continue

        category = MistakeCategory(
            name=cat_data["name"],
            display_name=cat_data["display_name"],
            description=cat_data["description"],
            is_manual_only=cat_data["is_manual_only"],
            default_severity=cat_data["default_severity"],
            is_active=True,
        )
        session.add(category)
        await session.flush()
        category_map[cat_data["name"]] = category.id

    await session.commit()
    print(f"  Created/found {len(category_map)} categories")
    return category_map


async def seed_demo_user(session: AsyncSession) -> User:
    """Create or get demo user."""
    print("Creating demo user...")

    # Check if exists
    result = await session.execute(
        text("SELECT id FROM users WHERE email = :email"),
        {"email": DEMO_USER["email"]}
    )
    existing = result.scalar_one_or_none()

    if existing:
        result = await session.execute(
            text("SELECT * FROM users WHERE id = :id"),
            {"id": str(existing)}
        )
        print(f"  Demo user already exists: {DEMO_USER['email']}")
        return

    user = User(
        id=uuid4(),
        name=DEMO_USER["name"],
        email=DEMO_USER["email"],
        password_hash=get_password_hash(DEMO_USER["password"]),
        license_type=DEMO_USER["license_type"],
        experience_level=DEMO_USER["experience_level"],
    )
    session.add(user)
    await session.commit()

    print(f"  Created demo user: {DEMO_USER['email']}")
    print(f"  Password: {DEMO_USER['password']}")

    return user


async def seed_lessons(
    session: AsyncSession,
    user_id,
    category_map: dict,
) -> None:
    """Create sample lessons with mistakes and route points."""
    print("Creating sample lessons...")

    for i, lesson_data in enumerate(SAMPLE_LESSONS):
        # Calculate times
        start_time = datetime.now() - timedelta(
            days=lesson_data["days_ago"],
            hours=random.randint(8, 18),
        )
        end_time = start_time + timedelta(minutes=lesson_data["duration_minutes"])

        # Create lesson
        lesson = Lesson(
            id=uuid4(),
            user_id=user_id,
            instructor_name=lesson_data["instructor_name"],
            start_time=start_time,
            end_time=end_time,
            notes=lesson_data["notes"],
            tags=lesson_data["tags"],
            total_distance_km=lesson_data["distance_km"],
            avg_speed_kmh=lesson_data["avg_speed"],
            max_speed_kmh=lesson_data["max_speed"],
            start_location={
                "type": "Point",
                "coordinates": [-74.0060 + random.uniform(-0.05, 0.05), 40.7128 + random.uniform(-0.05, 0.05)]
            },
            end_location={
                "type": "Point",
                "coordinates": [-74.0060 + random.uniform(-0.05, 0.05), 40.7128 + random.uniform(-0.05, 0.05)]
            },
        )
        session.add(lesson)
        await session.flush()

        # Create mistakes
        for category_name, count in lesson_data["mistake_counts"].items():
            if category_name not in category_map:
                continue

            for _ in range(count):
                severity = random.randint(2, 4)
                mistake_time = start_time + timedelta(
                    minutes=random.randint(5, lesson_data["duration_minutes"] - 5)
                )

                mistake = Mistake(
                    id=uuid4(),
                    lesson_id=lesson.id,
                    category_id=category_map[category_name],
                    description=f"Sample {category_name.replace('_', ' ')} mistake",
                    severity=severity,
                    timestamp=mistake_time,
                    location={
                        "type": "Point",
                        "coordinates": [-74.0060 + random.uniform(-0.03, 0.03), 40.7128 + random.uniform(-0.03, 0.03)]
                    },
                )
                session.add(mistake)

        # Create route points (simplified - just a few points)
        num_points = int(lesson_data["duration_minutes"] * 0.5)  # 1 point per 2 minutes
        for j in range(num_points):
            point_time = start_time + timedelta(minutes=j * 2)
            speed = lesson_data["avg_speed"] + random.uniform(-15, 15)
            speed = max(0, min(speed, lesson_data["max_speed"]))

            segment_type = SegmentType.CITY.value
            if speed > 80:
                segment_type = SegmentType.HIGHWAY.value
            elif speed > 50:
                segment_type = SegmentType.UNKNOWN.value

            point = RoutePoint(
                id=uuid4(),
                lesson_id=lesson.id,
                timestamp=point_time,
                latitude=40.7128 + random.uniform(-0.02, 0.02) + (j * 0.001),
                longitude=-74.0060 + random.uniform(-0.02, 0.02) + (j * 0.001),
                speed_kmh=speed,
                segment_type=segment_type,
            )
            session.add(point)

        print(f"  Created lesson {i + 1}/{len(SAMPLE_LESSONS)}: {lesson_data['tags']}")

    await session.commit()


async def seed_insight(session: AsyncSession, user_id) -> None:
    """Create a sample insight."""
    print("Creating sample insight...")

    insight = Insight(
        id=uuid4(),
        user_id=user_id,
        period_start=datetime.now().date() - timedelta(days=30),
        period_end=datetime.now().date(),
        readiness_score=68,
        summary_text="""Based on your 5 recorded lessons, your current readiness level is developing
        with a score of 68/100. You're making steady progress, especially in parking maneuvers and
        observation skills. However, lane changes and highway driving need more practice.
        Continue focusing on mirror checks before lane changes and maintaining safe following distance.""",
        strengths=[
            {"area": "Parking Maneuvers", "note": "Good parallel parking technique"},
            {"area": "Observation", "note": "Improving junction awareness"},
        ],
        weaknesses=[
            {"area": "Lane Change", "count": 4, "avg_severity": 3.2, "note": "Most common mistake area"},
            {"area": "Speed Control", "count": 3, "avg_severity": 2.8, "note": "Inconsistent speed on highways"},
        ],
        recommendations=[
            {"text": "Practice lane changes on multi-lane roads with focus on blind spot checks", "priority": "high"},
            {"text": "Use cruise control when available to maintain consistent highway speeds", "priority": "medium"},
            {"text": "Increase following distance, especially in wet conditions", "priority": "medium"},
        ],
        lesson_count=5,
        total_mistakes=14,
    )

    session.add(insight)
    await session.commit()
    print("  Created sample insight")


async def main():
    """Main seed function."""
    print("\n" + "=" * 60)
    print("Driving Lessons Database Seed Script")
    print("=" * 60 + "\n")

    # Create engine
    engine = create_async_engine(get_database_url(), echo=False)

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        try:
            # Seed data
            category_map = await seed_categories(session)

            # Get or create demo user
            result = await session.execute(
                text("SELECT id FROM users WHERE email = :email"),
                {"email": DEMO_USER["email"]}
            )
            user_id = result.scalar_one_or_none()

            if not user_id:
                user = await seed_demo_user(session)
                user_id = user.id if user else None

                if user_id:
                    await seed_lessons(session, user_id, category_map)
                    await seed_insight(session, user_id)
            else:
                print("Demo user already exists, skipping lesson/insight creation")

            print("\n" + "=" * 60)
            print("Seed completed successfully!")
            print("=" * 60)
            print(f"\nDemo Account:")
            print(f"  Email: {DEMO_USER['email']}")
            print(f"  Password: {DEMO_USER['password']}")
            print()

        except Exception as e:
            print(f"\nError: {e}")
            await session.rollback()
            raise
        finally:
            await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
