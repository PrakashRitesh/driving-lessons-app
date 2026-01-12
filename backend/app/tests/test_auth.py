# =============================================================================
# Authentication Tests
# =============================================================================
# Unit tests for authentication endpoints and security utilities.
#
# Tests cover:
#   - User signup (success and failure cases)
#   - User login (success and failure cases)
#   - JWT token validation
#   - Password hashing and verification
#   - Protected endpoint access
# =============================================================================

import pytest
from httpx import AsyncClient

from app.models.user import User
from app.utils.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    decode_access_token,
)


# =============================================================================
# Password Hashing Tests
# =============================================================================

class TestPasswordHashing:
    """Tests for password hashing utilities."""

    def test_password_hash_is_different_from_plain(self):
        """Hashed password should not equal the plain password."""
        password = "securepassword123"
        hashed = get_password_hash(password)

        assert hashed != password
        assert len(hashed) > len(password)

    def test_password_verification_success(self):
        """Correct password should verify successfully."""
        password = "securepassword123"
        hashed = get_password_hash(password)

        assert verify_password(password, hashed) is True

    def test_password_verification_failure(self):
        """Incorrect password should fail verification."""
        password = "securepassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)

        assert verify_password(wrong_password, hashed) is False

    def test_same_password_different_hashes(self):
        """Same password should produce different hashes (due to salting)."""
        password = "securepassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)

        assert hash1 != hash2
        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


# =============================================================================
# JWT Token Tests
# =============================================================================

class TestJWTToken:
    """Tests for JWT token generation and validation."""

    def test_create_access_token(self):
        """Should create a valid JWT token."""
        user_id = "test-user-id-123"
        token = create_access_token(data={"sub": user_id})

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_decode_access_token_success(self):
        """Should decode a valid JWT token correctly."""
        user_id = "test-user-id-123"
        token = create_access_token(data={"sub": user_id})

        payload = decode_access_token(token)

        assert payload is not None
        assert payload.get("sub") == user_id

    def test_decode_invalid_token(self):
        """Should return None for invalid token."""
        invalid_token = "invalid.jwt.token"

        payload = decode_access_token(invalid_token)

        assert payload is None

    def test_decode_expired_token(self):
        """Should return None for expired token."""
        from datetime import timedelta

        user_id = "test-user-id-123"
        # Create token that expires immediately
        token = create_access_token(
            data={"sub": user_id},
            expires_delta=timedelta(seconds=-1),
        )

        payload = decode_access_token(token)

        assert payload is None


# =============================================================================
# Signup Endpoint Tests
# =============================================================================

class TestSignup:
    """Tests for the signup endpoint."""

    @pytest.mark.asyncio
    async def test_signup_success(self, client: AsyncClient):
        """Should create a new user successfully."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "name": "New User",
                "email": "newuser@example.com",
                "password": "securepassword123",
                "license_type": "automatic",
                "experience_level": "beginner",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["user"]["email"] == "newuser@example.com"
        assert data["user"]["name"] == "New User"
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        # Password should not be in response
        assert "password" not in data["user"]
        assert "password_hash" not in data["user"]

    @pytest.mark.asyncio
    async def test_signup_duplicate_email(
        self,
        client: AsyncClient,
        test_user: User,
    ):
        """Should fail when email already exists."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "name": "Another User",
                "email": test_user.email,  # Same email as test_user
                "password": "securepassword123",
            },
        )

        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_signup_invalid_email(self, client: AsyncClient):
        """Should fail with invalid email format."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "name": "New User",
                "email": "not-an-email",
                "password": "securepassword123",
            },
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_signup_short_password(self, client: AsyncClient):
        """Should fail with too short password."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "name": "New User",
                "email": "newuser@example.com",
                "password": "short",  # Less than 6 characters
            },
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_signup_missing_required_fields(self, client: AsyncClient):
        """Should fail when required fields are missing."""
        response = await client.post(
            "/api/auth/signup",
            json={
                "name": "New User",
                # Missing email and password
            },
        )

        assert response.status_code == 422


# =============================================================================
# Login Endpoint Tests
# =============================================================================

class TestLogin:
    """Tests for the login endpoint."""

    @pytest.mark.asyncio
    async def test_login_success(
        self,
        client: AsyncClient,
        test_user: User,
    ):
        """Should login successfully with correct credentials."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": test_user.email,
                "password": "testpassword123",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == test_user.email

    @pytest.mark.asyncio
    async def test_login_wrong_password(
        self,
        client: AsyncClient,
        test_user: User,
    ):
        """Should fail with incorrect password."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": test_user.email,
                "password": "wrongpassword",
            },
        )

        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Should fail with non-existent email."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "nonexistent@example.com",
                "password": "somepassword",
            },
        )

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_login_invalid_email_format(self, client: AsyncClient):
        """Should fail with invalid email format."""
        response = await client.post(
            "/api/auth/login",
            json={
                "email": "not-an-email",
                "password": "somepassword",
            },
        )

        assert response.status_code == 422


# =============================================================================
# Protected Endpoint Tests
# =============================================================================

class TestProtectedEndpoints:
    """Tests for protected endpoint access."""

    @pytest.mark.asyncio
    async def test_get_current_user_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
        test_user: User,
    ):
        """Should return current user with valid token."""
        response = await client.get("/api/me", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["name"] == test_user.name

    @pytest.mark.asyncio
    async def test_get_current_user_no_token(self, client: AsyncClient):
        """Should fail without authentication token."""
        response = await client.get("/api/me")

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_current_user_invalid_token(self, client: AsyncClient):
        """Should fail with invalid token."""
        response = await client.get(
            "/api/me",
            headers={"Authorization": "Bearer invalid-token"},
        )

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_current_user_malformed_header(self, client: AsyncClient):
        """Should fail with malformed Authorization header."""
        response = await client.get(
            "/api/me",
            headers={"Authorization": "NotBearer token"},
        )

        assert response.status_code == 401


# =============================================================================
# Logout Tests
# =============================================================================

class TestLogout:
    """Tests for the logout endpoint."""

    @pytest.mark.asyncio
    async def test_logout_success(
        self,
        client: AsyncClient,
        auth_headers: dict,
    ):
        """Should logout successfully."""
        response = await client.post("/api/auth/logout", headers=auth_headers)

        assert response.status_code == 200
        assert "success" in response.json()["message"].lower()

    @pytest.mark.asyncio
    async def test_logout_no_auth(self, client: AsyncClient):
        """Should fail logout without authentication."""
        response = await client.post("/api/auth/logout")

        assert response.status_code == 401
