# =============================================================================
# User Schemas
# =============================================================================
# Pydantic schemas for user-related API operations including authentication,
# user creation, profile updates, and JWT token handling.
#
# Schemas:
#   - UserCreate: Registration request
#   - UserUpdate: Profile update request
#   - UserResponse: User data response (excludes password)
#   - LoginRequest: Login credentials
#   - Token: JWT token response
#   - TokenData: Decoded token payload
# =============================================================================

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.utils.constants import LicenseType, ExperienceLevel


# =============================================================================
# Authentication Schemas
# =============================================================================

class LoginRequest(BaseModel):
    """
    Schema for user login request.

    Used to validate login credentials submitted by the user.

    Attributes:
        email: User's email address.
        password: User's password (plain text, will be verified against hash).

    Example:
        {
            "email": "john@example.com",
            "password": "securepassword123"
        }
    """
    email: EmailStr = Field(
        ...,
        description="User's email address"
    )
    password: str = Field(
        ...,
        min_length=6,
        description="User's password (minimum 6 characters)"
    )


class Token(BaseModel):
    """
    Schema for JWT token response after successful login.

    Returned to the client after successful authentication.

    Attributes:
        access_token: The JWT access token string.
        token_type: Type of token (always "bearer").

    Example:
        {
            "access_token": "eyJhbGciOiJIUzI1NiIs...",
            "token_type": "bearer"
        }
    """
    access_token: str = Field(
        ...,
        description="JWT access token"
    )
    token_type: str = Field(
        default="bearer",
        description="Token type (always 'bearer')"
    )


class TokenData(BaseModel):
    """
    Schema for decoded JWT token payload.

    Used internally to validate and extract data from JWT tokens.

    Attributes:
        email: The email address stored in the token (subject claim).
    """
    email: Optional[str] = Field(
        default=None,
        description="Email from token subject claim"
    )


# =============================================================================
# User CRUD Schemas
# =============================================================================

class UserBase(BaseModel):
    """
    Base schema with common user fields.

    This is the parent class for other user schemas, containing
    fields that are shared across create, update, and response schemas.
    """
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="User's full name"
    )
    email: EmailStr = Field(
        ...,
        description="User's email address (must be unique)"
    )


class UserCreate(UserBase):
    """
    Schema for user registration request.

    Contains all fields needed to create a new user account.

    Attributes:
        name: User's full name.
        email: User's email address (must be unique).
        password: User's password (will be hashed before storage).
        license_type: Type of driving license (manual/automatic).
        experience_level: Current driving experience level.

    Example:
        {
            "name": "John Doe",
            "email": "john@example.com",
            "password": "securepassword123",
            "license_type": "manual",
            "experience_level": "beginner"
        }
    """
    password: str = Field(
        ...,
        min_length=6,
        max_length=100,
        description="User's password (minimum 6 characters)"
    )
    license_type: Optional[LicenseType] = Field(
        default=None,
        description="Type of driving license (manual or automatic)"
    )
    experience_level: Optional[ExperienceLevel] = Field(
        default=ExperienceLevel.BEGINNER,
        description="Current driving experience level"
    )

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        """
        Validate password meets minimum requirements.

        Currently checks for minimum length only.
        Can be extended for complexity requirements.
        """
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters long")
        return v


class UserUpdate(BaseModel):
    """
    Schema for updating user profile.

    All fields are optional - only provided fields will be updated.

    Attributes:
        name: Updated full name.
        license_type: Updated license type.
        experience_level: Updated experience level.

    Example:
        {
            "name": "John Smith",
            "license_type": "automatic"
        }
    """
    name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Updated full name"
    )
    license_type: Optional[LicenseType] = Field(
        default=None,
        description="Updated license type"
    )
    experience_level: Optional[ExperienceLevel] = Field(
        default=None,
        description="Updated experience level"
    )


class UserResponse(BaseModel):
    """
    Schema for user data in API responses.

    Excludes sensitive data like password hash.

    Attributes:
        id: Unique user identifier.
        name: User's full name.
        email: User's email address.
        license_type: Type of driving license.
        experience_level: Current experience level.
        created_at: Account creation timestamp.
        updated_at: Last profile update timestamp.

    Example:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "name": "John Doe",
            "email": "john@example.com",
            "license_type": "manual",
            "experience_level": "beginner",
            "created_at": "2024-01-15T10:30:00",
            "updated_at": "2024-01-15T10:30:00"
        }
    """
    id: UUID = Field(..., description="Unique user identifier")
    name: str = Field(..., description="User's full name")
    email: EmailStr = Field(..., description="User's email address")
    license_type: Optional[LicenseType] = Field(
        default=None,
        description="Type of driving license"
    )
    experience_level: Optional[ExperienceLevel] = Field(
        default=None,
        description="Current experience level"
    )
    created_at: datetime = Field(..., description="Account creation timestamp")
    updated_at: datetime = Field(..., description="Last profile update timestamp")

    model_config = {
        "from_attributes": True,  # Allow creation from ORM models
    }


class UserInDB(UserResponse):
    """
    Schema for user data as stored in database.

    Extends UserResponse with the password hash. Used internally only,
    never returned in API responses.

    Attributes:
        password_hash: BCrypt hashed password.
    """
    password_hash: str = Field(..., description="Hashed password (internal use only)")
