# =============================================================================
# Readiness Scoring Tests
# =============================================================================
# Unit tests for the readiness scoring algorithm and insights service.
#
# Tests cover:
#   - Readiness score calculation
#   - Score boundaries (0-100)
#   - Penalty calculations
#   - Trend analysis
#   - Insight generation
# =============================================================================

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, patch
from httpx import AsyncClient

from app.models.user import User
from app.models.lesson import Lesson
from app.models.mistake import Mistake, MistakeCategory
from app.services.readiness_service import ReadinessService


# =============================================================================
# ReadinessService Unit Tests
# =============================================================================

class TestReadinessService:
    """Tests for the ReadinessService class."""

    def test_calculate_severity_penalty(self):
        """Should calculate correct penalty for severity levels."""
        service = ReadinessService()

        # Severity 1 (minor) - lowest penalty
        assert service._calculate_severity_penalty(1) == 2

        # Severity 3 (moderate)
        assert service._calculate_severity_penalty(3) == 6

        # Severity 5 (critical) - highest penalty
        assert service._calculate_severity_penalty(5) == 10

    def test_base_score_is_100(self):
        """Base score should start at 100."""
        service = ReadinessService()
        assert service.BASE_SCORE == 100

    def test_score_never_below_zero(self):
        """Score should never go below 0."""
        service = ReadinessService()

        # Simulate many high-severity mistakes
        mistakes_data = [
            {"severity": 5, "category": "test"} for _ in range(50)
        ]

        score = service._calculate_raw_score(mistakes_data, [])
        assert score >= 0

    def test_score_never_above_100(self):
        """Score should never exceed 100."""
        service = ReadinessService()

        # Even with no mistakes, score should not exceed 100
        score = service._calculate_raw_score([], [])
        assert score <= 100

    def test_category_diversity_penalty(self):
        """Should apply penalty when same category repeated 3+ times."""
        service = ReadinessService()

        # 4 mistakes in same category should incur diversity penalty
        mistakes_data = [
            {"severity": 2, "category": "lane_change"},
            {"severity": 2, "category": "lane_change"},
            {"severity": 2, "category": "lane_change"},
            {"severity": 2, "category": "lane_change"},
        ]

        score_with_diversity = service._calculate_raw_score(mistakes_data, [])

        # 4 mistakes in different categories (no diversity penalty)
        mistakes_varied = [
            {"severity": 2, "category": "lane_change"},
            {"severity": 2, "category": "speed_control"},
            {"severity": 2, "category": "signaling"},
            {"severity": 2, "category": "observation"},
        ]

        score_varied = service._calculate_raw_score(mistakes_varied, [])

        # Score with diversity penalty should be lower
        assert score_with_diversity < score_varied

    def test_improvement_trend_bonus(self):
        """Should add bonus for improvement trend."""
        service = ReadinessService()

        # Create improving trend data (fewer mistakes in recent lessons)
        trend_data = [
            {"date": datetime.now() - timedelta(days=14), "mistakes": 8},
            {"date": datetime.now() - timedelta(days=7), "mistakes": 5},
            {"date": datetime.now(), "mistakes": 2},
        ]

        bonus = service._calculate_trend_bonus(trend_data)
        assert bonus > 0

    def test_worsening_trend_no_bonus(self):
        """Should not add bonus for worsening trend."""
        service = ReadinessService()

        # Create worsening trend data
        trend_data = [
            {"date": datetime.now() - timedelta(days=14), "mistakes": 2},
            {"date": datetime.now() - timedelta(days=7), "mistakes": 5},
            {"date": datetime.now(), "mistakes": 8},
        ]

        bonus = service._calculate_trend_bonus(trend_data)
        assert bonus == 0

    def test_readiness_label_mapping(self):
        """Should return correct labels for score ranges."""
        service = ReadinessService()

        # Test various score ranges
        assert "not ready" in service.get_readiness_label(20).lower()
        assert "developing" in service.get_readiness_label(45).lower()
        assert "progressing" in service.get_readiness_label(65).lower()
        assert "ready" in service.get_readiness_label(85).lower()


# =============================================================================
# Readiness API Endpoint Tests
# =============================================================================

class TestReadinessEndpoint:
    """Tests for the readiness score API endpoint."""

    @pytest.mark.asyncio
    async def test_get_readiness_no_lessons(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return default score when no lessons exist."""
        response = await client.get("/api/insights/readiness", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "readiness_score" in data
        assert "readiness_label" in data
        # With no lessons, score should be at or near maximum
        assert data["readiness_score"] >= 90

    @pytest.mark.asyncio
    async def test_get_readiness_with_lessons(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lessons_with_mistakes: list,
    ):
        """Should calculate score based on lessons and mistakes."""
        response = await client.get("/api/insights/readiness", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "readiness_score" in data
        assert 0 <= data["readiness_score"] <= 100
        assert data["readiness_label"] is not None

    @pytest.mark.asyncio
    async def test_readiness_unauthorized(self, client: AsyncClient):
        """Should fail without authentication."""
        response = await client.get("/api/insights/readiness")

        assert response.status_code == 401


# =============================================================================
# Insights Generation Tests
# =============================================================================

class TestInsightsGeneration:
    """Tests for the insights generation endpoint."""

    @pytest.mark.asyncio
    async def test_generate_insights_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lessons_with_mistakes: list,
    ):
        """Should generate insights successfully."""
        with patch("app.services.ai_service.AIService.generate_summary") as mock_ai:
            mock_ai.return_value = {
                "summary": "Test summary",
                "strengths": [{"area": "test", "note": "Good"}],
                "weaknesses": [{"area": "test", "note": "Needs work"}],
                "recommendations": [{"text": "Practice more", "priority": "high"}],
            }

            response = await client.post(
                "/api/insights/generate",
                headers=auth_headers,
                json={"period_days": 30},
            )

            assert response.status_code == 200
            data = response.json()
            assert "readiness_score" in data
            assert "summary_text" in data
            assert "strengths" in data
            assert "weaknesses" in data
            assert "recommendations" in data

    @pytest.mark.asyncio
    async def test_generate_insights_no_lessons(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should handle case when no lessons exist."""
        response = await client.post(
            "/api/insights/generate",
            headers=auth_headers,
            json={"period_days": 30},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["lesson_count"] == 0

    @pytest.mark.asyncio
    async def test_generate_insights_custom_period(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lessons_with_mistakes: list,
    ):
        """Should respect custom period_days parameter."""
        with patch("app.services.ai_service.AIService.generate_summary") as mock_ai:
            mock_ai.return_value = {
                "summary": "Test summary",
                "strengths": [],
                "weaknesses": [],
                "recommendations": [],
            }

            response = await client.post(
                "/api/insights/generate",
                headers=auth_headers,
                json={"period_days": 7},  # Only last 7 days
            )

            assert response.status_code == 200
            data = response.json()
            # Period should be 7 days
            period_start = datetime.fromisoformat(data["period_start"])
            period_end = datetime.fromisoformat(data["period_end"])
            assert (period_end - period_start).days == 7


# =============================================================================
# Insights History Tests
# =============================================================================

class TestInsightsHistory:
    """Tests for retrieving historical insights."""

    @pytest.mark.asyncio
    async def test_get_insights_empty(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return empty list when no insights exist."""
        response = await client.get("/api/insights", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["insights"] == []
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_get_weekly_summary(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lessons_with_mistakes: list,
    ):
        """Should return weekly summary data."""
        response = await client.get(
            "/api/insights/weekly",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "lesson_count" in data
        assert "total_distance" in data
        assert "total_mistakes" in data
        assert "most_common_mistake" in data


# =============================================================================
# Edge Cases Tests
# =============================================================================

class TestReadinessEdgeCases:
    """Tests for edge cases in readiness calculation."""

    def test_empty_mistakes_list(self):
        """Should handle empty mistakes list."""
        service = ReadinessService()
        score = service._calculate_raw_score([], [])
        assert score == 100  # Perfect score with no mistakes

    def test_single_minor_mistake(self):
        """Should calculate correct score for single minor mistake."""
        service = ReadinessService()
        mistakes = [{"severity": 1, "category": "test"}]
        score = service._calculate_raw_score(mistakes, [])
        assert score == 98  # 100 - 2 (minor penalty)

    def test_mixed_severity_mistakes(self):
        """Should calculate combined penalty for mixed severities."""
        service = ReadinessService()
        mistakes = [
            {"severity": 1, "category": "a"},  # -2
            {"severity": 3, "category": "b"},  # -6
            {"severity": 5, "category": "c"},  # -10
        ]
        score = service._calculate_raw_score(mistakes, [])
        assert score == 82  # 100 - 18

    def test_score_with_only_trend_data(self):
        """Should calculate score correctly with trend data but no recent mistakes."""
        service = ReadinessService()

        trend_data = [
            {"date": datetime.now() - timedelta(days=7), "mistakes": 10},
            {"date": datetime.now(), "mistakes": 0},
        ]

        # No recent mistakes, improving trend
        score = service._calculate_raw_score([], trend_data)
        # Should be 100 (perfect) + trend bonus (capped at 100)
        assert score == 100
