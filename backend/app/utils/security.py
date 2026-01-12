# =============================================================================
# Security Utilities Module
# =============================================================================
# This module provides security-related functions for the application,
# including password hashing, verification, and JWT token management.
#
# Security Best Practices Implemented:
#   - BCrypt password hashing with automatic salting
#   - JWT tokens with expiration and secure signing
#   - Constant-time password comparison to prevent timing attacks
#
# Usage:
#   from app.utils.security import get_password_hash, verify_password
#
#   # Hash a password for storage
#   hashed = get_password_hash("user_password")
#
#   # Verify a password against stored hash
#   is_valid = verify_password("user_password", hashed)
# =============================================================================

from datetime import datetime, timedelta, timezone
from typing import Optional, Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings


# =============================================================================
# Password Hashing Configuration
# =============================================================================

# Create password context with BCrypt as the hashing algorithm
# BCrypt automatically handles salting and is resistant to rainbow table attacks
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",  # Automatically upgrade old hashes to new schemes
)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a hashed password.

    This function uses constant-time comparison to prevent timing attacks.
    The BCrypt algorithm handles the salt extraction and comparison internally.

    Args:
        plain_password: The plain text password to verify.
        hashed_password: The BCrypt hashed password from the database.

    Returns:
        bool: True if the password matches, False otherwise.

    Example:
        >>> stored_hash = "$2b$12$..."  # From database
        >>> verify_password("mypassword", stored_hash)
        True
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a plain text password using BCrypt.

    BCrypt automatically generates a random salt and includes it in the
    resulting hash. The hash is safe to store in the database.

    Args:
        password: The plain text password to hash.

    Returns:
        str: BCrypt hashed password (includes salt, ~60 characters).

    Example:
        >>> hash = get_password_hash("mypassword")
        >>> hash
        '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.S...'
    """
    return pwd_context.hash(password)


# =============================================================================
# JWT Token Management
# =============================================================================

def create_access_token(
    data: dict,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token with the given payload.

    The token includes an expiration time and is signed using the
    application's secret key. The payload should include user identification
    information (typically the user ID or email).

    Args:
        data: Dictionary containing the token payload (e.g., {"sub": "user_id"}).
        expires_delta: Optional custom expiration time. If not provided,
                      uses the configured ACCESS_TOKEN_EXPIRE_MINUTES.

    Returns:
        str: Encoded JWT token string.

    Example:
        >>> token = create_access_token({"sub": "user@example.com"})
        >>> token
        'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...'

    Note:
        The "sub" (subject) claim is a JWT standard for identifying the
        principal that is the subject of the token.
    """
    # Create a copy to avoid modifying the original data
    to_encode = data.copy()

    # Calculate expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    # Add expiration claim to the payload
    to_encode.update({"exp": expire})

    # Encode and sign the token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT access token.

    This function verifies the token signature and checks that it hasn't
    expired. If validation fails for any reason, None is returned.

    Args:
        token: The JWT token string to decode.

    Returns:
        dict: The decoded token payload if valid, None otherwise.

    Example:
        >>> payload = decode_access_token(token)
        >>> if payload:
        ...     user_id = payload.get("sub")
        ... else:
        ...     # Token is invalid or expired
        ...     pass

    Security Note:
        Always handle the None return case appropriately. A None return
        indicates the token is invalid, expired, or tampered with.
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        # Token is invalid, expired, or signature verification failed
        return None


def get_token_subject(token: str) -> Optional[str]:
    """
    Extract the subject (user identifier) from a JWT token.

    This is a convenience function that decodes the token and returns
    just the subject claim, which typically contains the user's email
    or ID.

    Args:
        token: The JWT token string.

    Returns:
        str: The subject claim value if token is valid, None otherwise.

    Example:
        >>> email = get_token_subject(token)
        >>> if email:
        ...     user = await get_user_by_email(email)
    """
    payload = decode_access_token(token)
    if payload:
        return payload.get("sub")
    return None
