# =============================================================================
# Lessons Tests
# =============================================================================
# Unit tests for lesson management endpoints.
#
# Tests cover:
#   - Creating lessons
#   - Listing user lessons
#   - Getting lesson details
#   - Updating lessons
#   - Deleting lessons
#   - Managing active lessons
# =============================================================================

import pytest
from datetime import datetime, timedelta
from httpx import AsyncClient

from app.models.user import User
from app.models.lesson import Lesson


# =============================================================================
# Create Lesson Tests
# =============================================================================

class TestCreateLesson:
    """Tests for lesson creation endpoint."""

    @pytest.mark.asyncio
    async def test_create_lesson_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should create a new lesson successfully."""
        response = await client.post(
            "/api/lessons",
            headers=auth_headers,
            json={
                "instructor_name": "John Smith",
                "notes": "First highway lesson",
                "tags": ["highway", "morning"],
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["instructor_name"] == "John Smith"
        assert data["notes"] == "First highway lesson"
        assert "highway" in data["tags"]
        assert data["start_time"] is not None
        assert data["end_time"] is None  # Active lesson

    @pytest.mark.asyncio
    async def test_create_lesson_minimal(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should create lesson with minimal data."""
        response = await client.post(
            "/api/lessons",
            headers=auth_headers,
            json={},  # All fields optional
        )

        assert response.status_code == 201
        data = response.json()
        assert data["start_time"] is not None

    @pytest.mark.asyncio
    async def test_create_lesson_unauthorized(self, client: AsyncClient):
        """Should fail without authentication."""
        response = await client.post(
            "/api/lessons",
            json={"instructor_name": "John Smith"},
        )

        assert response.status_code == 401


# =============================================================================
# List Lessons Tests
# =============================================================================

class TestListLessons:
    """Tests for listing lessons endpoint."""

    @pytest.mark.asyncio
    async def test_list_lessons_empty(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return empty list when no lessons exist."""
        response = await client.get("/api/lessons", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["lessons"] == []
        assert data["total"] == 0

    @pytest.mark.asyncio
    async def test_list_lessons_with_data(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,
    ):
        """Should return lessons for the user."""
        response = await client.get("/api/lessons", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["lessons"]) == 1
        assert data["lessons"][0]["id"] == str(test_lesson.id)

    @pytest.mark.asyncio
    async def test_list_lessons_pagination(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lessons_with_mistakes: list,
    ):
        """Should support pagination."""
        # Get first page
        response = await client.get(
            "/api/lessons?limit=2&offset=0",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["lessons"]) == 2
        assert data["total"] == 5

        # Get second page
        response = await client.get(
            "/api/lessons?limit=2&offset=2",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["lessons"]) == 2

    @pytest.mark.asyncio
    async def test_list_lessons_unauthorized(self, client: AsyncClient):
        """Should fail without authentication."""
        response = await client.get("/api/lessons")

        assert response.status_code == 401


# =============================================================================
# Get Lesson Detail Tests
# =============================================================================

class TestGetLesson:
    """Tests for getting lesson details."""

    @pytest.mark.asyncio
    async def test_get_lesson_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,
    ):
        """Should return lesson details."""
        response = await client.get(
            f"/api/lessons/{test_lesson.id}",
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(test_lesson.id)
        assert data["instructor_name"] == test_lesson.instructor_name
        assert data["notes"] == test_lesson.notes

    @pytest.mark.asyncio
    async def test_get_lesson_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return 404 for non-existent lesson."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await client.get(
            f"/api/lessons/{fake_id}",
            headers=auth_headers,
        )

        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_lesson_invalid_id(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return 422 for invalid UUID."""
        response = await client.get(
            "/api/lessons/not-a-uuid",
            headers=auth_headers,
        )

        assert response.status_code == 422


# =============================================================================
# Update Lesson Tests
# =============================================================================

class TestUpdateLesson:
    """Tests for updating lessons."""

    @pytest.mark.asyncio
    async def test_update_lesson_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,
    ):
        """Should update lesson successfully."""
        response = await client.put(
            f"/api/lessons/{test_lesson.id}",
            headers=auth_headers,
            json={
                "notes": "Updated notes",
                "tags": ["city", "afternoon", "rain"],
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["notes"] == "Updated notes"
        assert "rain" in data["tags"]

    @pytest.mark.asyncio
    async def test_update_lesson_partial(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,
    ):
        """Should allow partial updates."""
        original_notes = test_lesson.notes

        response = await client.put(
            f"/api/lessons/{test_lesson.id}",
            headers=auth_headers,
            json={"instructor_name": "Jane Doe"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["instructor_name"] == "Jane Doe"
        # Original notes should be preserved
        assert data["notes"] == original_notes

    @pytest.mark.asyncio
    async def test_update_lesson_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return 404 for non-existent lesson."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await client.put(
            f"/api/lessons/{fake_id}",
            headers=auth_headers,
            json={"notes": "New notes"},
        )

        assert response.status_code == 404


# =============================================================================
# Delete Lesson Tests
# =============================================================================

class TestDeleteLesson:
    """Tests for deleting lessons."""

    @pytest.mark.asyncio
    async def test_delete_lesson_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,
    ):
        """Should delete lesson successfully."""
        response = await client.delete(
            f"/api/lessons/{test_lesson.id}",
            headers=auth_headers,
        )

        assert response.status_code == 200

        # Verify deletion
        response = await client.get(
            f"/api/lessons/{test_lesson.id}",
            headers=auth_headers,
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_lesson_not_found(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return 404 for non-existent lesson."""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = await client.delete(
            f"/api/lessons/{fake_id}",
            headers=auth_headers,
        )

        assert response.status_code == 404


# =============================================================================
# End Lesson Tests
# =============================================================================

class TestEndLesson:
    """Tests for ending active lessons."""

    @pytest.mark.asyncio
    async def test_end_lesson_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should end an active lesson successfully."""
        # First create an active lesson
        create_response = await client.post(
            "/api/lessons",
            headers=auth_headers,
            json={"instructor_name": "Test Instructor"},
        )
        lesson_id = create_response.json()["id"]

        # End the lesson
        response = await client.post(
            f"/api/lessons/{lesson_id}/end",
            headers=auth_headers,
            json={
                "end_location": {
                    "type": "Point",
                    "coordinates": [-74.0060, 40.7128],
                },
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["end_time"] is not None
        assert data["end_location"] is not None

    @pytest.mark.asyncio
    async def test_end_already_ended_lesson(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,  # This lesson is already ended
    ):
        """Should fail when trying to end an already ended lesson."""
        response = await client.post(
            f"/api/lessons/{test_lesson.id}/end",
            headers=auth_headers,
            json={},
        )

        assert response.status_code == 400
        assert "already ended" in response.json()["detail"].lower()


# =============================================================================
# Active Lesson Tests
# =============================================================================

class TestActiveLesson:
    """Tests for active lesson management."""

    @pytest.mark.asyncio
    async def test_get_active_lesson_exists(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should return the active lesson when one exists."""
        # Create an active lesson
        await client.post(
            "/api/lessons",
            headers=auth_headers,
            json={"instructor_name": "Active Instructor"},
        )

        response = await client.get("/api/lessons/active", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["instructor_name"] == "Active Instructor"
        assert data["end_time"] is None

    @pytest.mark.asyncio
    async def test_get_active_lesson_none(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_lesson: Lesson,  # This is a completed lesson
    ):
        """Should return 404 when no active lesson exists."""
        response = await client.get("/api/lessons/active", headers=auth_headers)

        assert response.status_code == 404
