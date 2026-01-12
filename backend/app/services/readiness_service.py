# =============================================================================
# Readiness Score Service
# =============================================================================
# This module provides the business logic for calculating driving exam
# readiness scores based on lesson history and mistake patterns.
#
# Algorithm Overview:
#   1. Start with base score of 100
#   2. Subtract penalties based on mistake severity
#   3. Apply category diversity penalty for repeated mistakes
#   4. Add bonus for improvement trends
#   5. Clamp result to 0-100 range
#
# The algorithm is documented in detail below and in the docs folder.
# =============================================================================

from collections import Counter
from datetime import date, timedelta
from typing import List, Dict, Any, Optional, Tuple
from uuid import UUID

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.lesson import Lesson
from app.models.mistake import Mistake, MistakeCategory
from app.utils.constants import (
    READINESS_BASE_SCORE,
    SEVERITY_PENALTIES,
    REPEATED_CATEGORY_PENALTY,
    IMPROVEMENT_BONUS,
    MIN_READINESS_SCORE,
    MAX_READINESS_SCORE,
    TREND_LESSON_COUNT,
)


class ReadinessService:
    """
    Service for calculating driving exam readiness scores.

    This class implements the readiness scoring algorithm that evaluates
    a student's preparedness for the driving exam based on their lesson
    history and mistake patterns.

    The algorithm considers:
    - Severity-weighted mistake penalties
    - Category concentration (repeated mistakes in same area)
    - Improvement trends over recent lessons
    - Recency weighting (recent lessons matter more)

    Example:
        >>> service = ReadinessService(db_session)
        >>> score = await service.calculate_readiness(user_id)
        >>> print(f"Readiness: {score}%")
    """

    def __init__(self, db: AsyncSession):
        """
        Initialize the readiness service.

        Args:
            db: Async database session for queries.
        """
        self.db = db

    async def calculate_readiness(
        self,
        user_id: UUID,
        period_days: int = 30,
    ) -> int:
        """
        Calculate the readiness score for a user.

        This is the main entry point for readiness calculation.

        Args:
            user_id: UUID of the user.
            period_days: Number of days to analyze.

        Returns:
            int: Readiness score from 0 to 100.

        Algorithm:
            1. Retrieve lessons and mistakes from the period
            2. Calculate base penalty from mistakes
            3. Apply category concentration penalty
            4. Calculate trend bonus/penalty
            5. Return clamped score
        """
        # Get lessons from the period
        period_start = date.today() - timedelta(days=period_days)
        lessons = await self._get_lessons_in_period(user_id, period_start)

        if not lessons:
            # No lessons = no data to evaluate
            return 50  # Return neutral score

        # Aggregate all mistakes from lessons
        all_mistakes = await self._get_mistakes_from_lessons(
            [lesson.id for lesson in lessons]
        )

        if not all_mistakes:
            # No mistakes = perfect score
            return MAX_READINESS_SCORE

        # Calculate components
        severity_penalty = self._calculate_severity_penalty(all_mistakes)
        category_penalty = self._calculate_category_penalty(all_mistakes)
        trend_adjustment = await self._calculate_trend_adjustment(user_id, lessons)

        # Compute final score
        score = (
            READINESS_BASE_SCORE
            - severity_penalty
            - category_penalty
            + trend_adjustment
        )

        # Clamp to valid range
        return max(MIN_READINESS_SCORE, min(MAX_READINESS_SCORE, int(score)))

    async def get_detailed_analysis(
        self,
        user_id: UUID,
        period_days: int = 30,
    ) -> Dict[str, Any]:
        """
        Get detailed analysis data for insights generation.

        Returns comprehensive data about the user's performance.

        Args:
            user_id: UUID of the user.
            period_days: Number of days to analyze.

        Returns:
            dict: Detailed analysis including:
                - readiness_score: The calculated score
                - lesson_count: Number of lessons analyzed
                - total_mistakes: Total mistake count
                - mistakes_by_category: Breakdown by category
                - mistakes_by_severity: Breakdown by severity
                - strengths: Categories with few/no mistakes
                - weaknesses: Categories with most mistakes
                - trend: Improvement trend data
        """
        period_start = date.today() - timedelta(days=period_days)
        lessons = await self._get_lessons_in_period(user_id, period_start)

        if not lessons:
            return {
                "readiness_score": 50,
                "lesson_count": 0,
                "total_mistakes": 0,
                "mistakes_by_category": {},
                "mistakes_by_severity": {},
                "strengths": [],
                "weaknesses": [],
                "trend": "insufficient_data",
            }

        lesson_ids = [lesson.id for lesson in lessons]
        all_mistakes = await self._get_mistakes_from_lessons(lesson_ids)

        # Calculate score
        readiness_score = await self.calculate_readiness(user_id, period_days)

        # Aggregate by category
        mistakes_by_category = await self._aggregate_by_category(all_mistakes)

        # Aggregate by severity
        mistakes_by_severity = self._aggregate_by_severity(all_mistakes)

        # Identify strengths and weaknesses
        strengths, weaknesses = await self._identify_strengths_weaknesses(
            user_id, mistakes_by_category
        )

        # Calculate trend
        trend = await self._calculate_trend(user_id)

        return {
            "readiness_score": readiness_score,
            "lesson_count": len(lessons),
            "total_mistakes": len(all_mistakes),
            "mistakes_by_category": mistakes_by_category,
            "mistakes_by_severity": mistakes_by_severity,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "trend": trend,
        }

    # =========================================================================
    # Private Helper Methods
    # =========================================================================

    async def _get_lessons_in_period(
        self,
        user_id: UUID,
        period_start: date,
    ) -> List[Lesson]:
        """
        Get lessons for a user within a date range.

        Args:
            user_id: UUID of the user.
            period_start: Start date of the period.

        Returns:
            List of Lesson objects.
        """
        query = (
            select(Lesson)
            .where(
                and_(
                    Lesson.user_id == user_id,
                    func.date(Lesson.start_time) >= period_start,
                )
            )
            .order_by(Lesson.start_time.desc())
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def _get_mistakes_from_lessons(
        self,
        lesson_ids: List[UUID],
    ) -> List[Mistake]:
        """
        Get all mistakes from a list of lessons.

        Args:
            lesson_ids: List of lesson UUIDs.

        Returns:
            List of Mistake objects with category loaded.
        """
        if not lesson_ids:
            return []

        query = (
            select(Mistake)
            .where(Mistake.lesson_id.in_(lesson_ids))
            .options(selectinload(Mistake.category))
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())

    def _calculate_severity_penalty(self, mistakes: List[Mistake]) -> float:
        """
        Calculate penalty based on mistake severity.

        Each mistake contributes a penalty based on its severity level.
        Higher severity = higher penalty.

        Args:
            mistakes: List of Mistake objects.

        Returns:
            float: Total severity penalty.

        Formula:
            penalty = sum(SEVERITY_PENALTIES[mistake.severity] for each mistake)
        """
        total_penalty = 0.0

        for mistake in mistakes:
            severity = min(max(mistake.severity, 1), 5)  # Clamp to 1-5
            total_penalty += SEVERITY_PENALTIES.get(severity, 5)

        return total_penalty

    def _calculate_category_penalty(self, mistakes: List[Mistake]) -> float:
        """
        Calculate penalty for repeated mistakes in the same category.

        If a student makes the same type of mistake repeatedly, it
        indicates a persistent problem that needs focused attention.

        Args:
            mistakes: List of Mistake objects.

        Returns:
            float: Category concentration penalty.

        Formula:
            For each category with count > 3:
                penalty += (count - 3) * REPEATED_CATEGORY_PENALTY
        """
        # Count mistakes by category
        category_counts = Counter(m.category_id for m in mistakes)

        penalty = 0.0
        for category_id, count in category_counts.items():
            if count > 3:
                # Apply penalty for each mistake beyond the 3rd
                penalty += (count - 3) * REPEATED_CATEGORY_PENALTY

        return penalty

    async def _calculate_trend_adjustment(
        self,
        user_id: UUID,
        recent_lessons: List[Lesson],
    ) -> float:
        """
        Calculate adjustment based on improvement trend.

        Compares recent performance to earlier performance.
        Improvement = positive adjustment, decline = negative.

        Args:
            user_id: UUID of the user.
            recent_lessons: Recent lessons to compare.

        Returns:
            float: Trend adjustment (-5 to +5).
        """
        if len(recent_lessons) < TREND_LESSON_COUNT:
            return 0.0

        # Split into recent and earlier halves
        mid_point = len(recent_lessons) // 2
        recent_half = recent_lessons[:mid_point]
        earlier_half = recent_lessons[mid_point:]

        # Get mistake rates for each half
        recent_ids = [l.id for l in recent_half]
        earlier_ids = [l.id for l in earlier_half]

        recent_mistakes = await self._get_mistakes_from_lessons(recent_ids)
        earlier_mistakes = await self._get_mistakes_from_lessons(earlier_ids)

        # Calculate average mistakes per lesson
        recent_avg = len(recent_mistakes) / len(recent_half) if recent_half else 0
        earlier_avg = len(earlier_mistakes) / len(earlier_half) if earlier_half else 0

        # Determine trend
        if earlier_avg > 0:
            improvement_ratio = (earlier_avg - recent_avg) / earlier_avg
            if improvement_ratio > 0.2:  # 20% improvement
                return IMPROVEMENT_BONUS
            elif improvement_ratio < -0.2:  # 20% decline
                return -IMPROVEMENT_BONUS

        return 0.0

    async def _aggregate_by_category(
        self,
        mistakes: List[Mistake],
    ) -> Dict[str, Dict[str, Any]]:
        """
        Aggregate mistakes by category.

        Args:
            mistakes: List of Mistake objects.

        Returns:
            dict: Category name -> {count, avg_severity, category_id}
        """
        aggregation = {}

        for mistake in mistakes:
            if mistake.category:
                cat_name = mistake.category.display_name
                if cat_name not in aggregation:
                    aggregation[cat_name] = {
                        "category_id": mistake.category_id,
                        "count": 0,
                        "total_severity": 0,
                    }
                aggregation[cat_name]["count"] += 1
                aggregation[cat_name]["total_severity"] += mistake.severity

        # Calculate averages
        for cat_name in aggregation:
            count = aggregation[cat_name]["count"]
            total = aggregation[cat_name]["total_severity"]
            aggregation[cat_name]["avg_severity"] = round(total / count, 2) if count > 0 else 0
            del aggregation[cat_name]["total_severity"]

        return aggregation

    def _aggregate_by_severity(
        self,
        mistakes: List[Mistake],
    ) -> Dict[int, int]:
        """
        Aggregate mistakes by severity level.

        Args:
            mistakes: List of Mistake objects.

        Returns:
            dict: Severity level -> count
        """
        counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        for mistake in mistakes:
            severity = min(max(mistake.severity, 1), 5)
            counts[severity] += 1
        return counts

    async def _identify_strengths_weaknesses(
        self,
        user_id: UUID,
        mistakes_by_category: Dict[str, Dict[str, Any]],
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Identify user's strengths and weaknesses.

        Strengths: Categories with few or no mistakes
        Weaknesses: Categories with most mistakes and highest severity

        Args:
            user_id: UUID of the user.
            mistakes_by_category: Aggregated mistake data.

        Returns:
            Tuple of (strengths list, weaknesses list)
        """
        # Get all active categories
        result = await self.db.execute(
            select(MistakeCategory).where(MistakeCategory.is_active == True)
        )
        all_categories = {cat.display_name: cat for cat in result.scalars().all()}

        strengths = []
        weaknesses = []

        # Categories with mistakes - potential weaknesses
        sorted_by_count = sorted(
            mistakes_by_category.items(),
            key=lambda x: (x[1]["count"], x[1]["avg_severity"]),
            reverse=True,
        )

        # Top 3 weakness areas
        for cat_name, data in sorted_by_count[:3]:
            if data["count"] >= 2:  # At least 2 mistakes to be a weakness
                weaknesses.append({
                    "area": cat_name,
                    "count": data["count"],
                    "avg_severity": data["avg_severity"],
                    "note": f"Made {data['count']} mistakes (avg severity: {data['avg_severity']})",
                })

        # Categories without or with few mistakes - strengths
        for cat_name, category in all_categories.items():
            if cat_name not in mistakes_by_category:
                strengths.append({
                    "area": cat_name,
                    "note": "No mistakes recorded in this area",
                })
            elif mistakes_by_category[cat_name]["count"] <= 1:
                strengths.append({
                    "area": cat_name,
                    "note": "Very few mistakes in this area",
                })

        return strengths[:3], weaknesses  # Limit strengths to top 3

    async def _calculate_trend(self, user_id: UUID) -> str:
        """
        Calculate the overall trend direction.

        Args:
            user_id: UUID of the user.

        Returns:
            str: "improving", "stable", "declining", or "insufficient_data"
        """
        # Get last 10 lessons
        result = await self.db.execute(
            select(Lesson)
            .where(Lesson.user_id == user_id)
            .order_by(Lesson.start_time.desc())
            .limit(10)
        )
        lessons = list(result.scalars().all())

        if len(lessons) < 4:
            return "insufficient_data"

        # Get mistakes for each lesson
        lesson_mistakes = {}
        for lesson in lessons:
            mistakes_result = await self.db.execute(
                select(func.count()).select_from(Mistake).where(
                    Mistake.lesson_id == lesson.id
                )
            )
            lesson_mistakes[lesson.id] = mistakes_result.scalar() or 0

        # Compare first half to second half
        half = len(lessons) // 2
        recent = sum(lesson_mistakes[l.id] for l in lessons[:half])
        earlier = sum(lesson_mistakes[l.id] for l in lessons[half:])

        if earlier > 0:
            change = (earlier - recent) / earlier
            if change > 0.2:
                return "improving"
            elif change < -0.2:
                return "declining"

        return "stable"
