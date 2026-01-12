# =============================================================================
# Authentication Router
# =============================================================================
# This module provides API endpoints for user authentication including
# signup, login, logout, and token validation.
#
# Endpoints:
#   POST /api/auth/signup   - Create new user account
#   POST /api/auth/login    - Authenticate and get JWT token
#   POST /api/auth/logout   - Invalidate session (client-side)
#   GET  /api/me            - Get current user profile
#
# Security:
#   - Passwords are hashed with BCrypt before storage
#   - JWT tokens are used for session management
#   - Token validation is required for protected endpoints
# =============================================================================

from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserResponse,
    Token,
    LoginRequest,
)
from app.utils.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
)


# =============================================================================
# Router Configuration
# =============================================================================

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
    responses={
        401: {"description": "Unauthorized - Invalid credentials"},
        400: {"description": "Bad Request - Validation error"},
    },
)

# OAuth2 scheme for token extraction from Authorization header
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# =============================================================================
# Dependency Functions
# =============================================================================

async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    FastAPI dependency to get the current authenticated user.

    Extracts and validates the JWT token from the Authorization header,
    then retrieves the corresponding user from the database.

    Args:
        token: JWT token from Authorization header.
        db: Database session.

    Returns:
        User: The authenticated user object.

    Raises:
        HTTPException: 401 if token is invalid or user not found.

    Usage:
        @router.get("/protected")
        async def protected_route(user: User = Depends(get_current_user)):
            return {"message": f"Hello, {user.name}"}
    """
    # Define the exception to raise on authentication failure
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Decode and validate the token
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception

    # Extract email from token subject
    email: str = payload.get("sub")
    if email is None:
        raise credentials_exception

    # Retrieve user from database
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    return user


# =============================================================================
# Authentication Endpoints
# =============================================================================

@router.post(
    "/signup",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user account",
    description="""
    Register a new user account with email and password.

    The password will be securely hashed before storage.
    After successful registration, the user can log in to receive a JWT token.
    """,
)
async def signup(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Create a new user account.

    Args:
        user_data: User registration data including email, password, and profile.
        db: Database session.

    Returns:
        User: The newly created user (password hash excluded).

    Raises:
        HTTPException: 400 if email already exists.
    """
    # Check if email already exists
    existing_user = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    if existing_user.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create new user with hashed password
    new_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        license_type=user_data.license_type,
        experience_level=user_data.experience_level,
    )

    # Save to database
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return new_user


@router.post(
    "/login",
    response_model=Token,
    summary="Authenticate and get access token",
    description="""
    Authenticate with email and password to receive a JWT access token.

    The token should be included in the Authorization header for protected endpoints:
    `Authorization: Bearer <token>`

    Tokens expire after the configured duration (default: 24 hours).
    """,
)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: AsyncSession = Depends(get_db),
) -> Token:
    """
    Authenticate user and return JWT token.

    Uses OAuth2 password flow for compatibility with OpenAPI/Swagger UI.
    The 'username' field is used for the email address.

    Args:
        form_data: OAuth2 form with username (email) and password.
        db: Database session.

    Returns:
        Token: JWT access token and token type.

    Raises:
        HTTPException: 401 if credentials are invalid.
    """
    # Find user by email
    result = await db.execute(
        select(User).where(User.email == form_data.username)
    )
    user = result.scalar_one_or_none()

    # Verify user exists and password is correct
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires,
    )

    return Token(access_token=access_token, token_type="bearer")


@router.post(
    "/login/json",
    response_model=Token,
    summary="Login with JSON body",
    description="Alternative login endpoint that accepts JSON body instead of form data.",
)
async def login_json(
    credentials: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> Token:
    """
    Authenticate user with JSON body and return JWT token.

    This is an alternative to the form-based login endpoint,
    useful for mobile apps that prefer JSON requests.

    Args:
        credentials: Login credentials (email and password).
        db: Database session.

    Returns:
        Token: JWT access token and token type.

    Raises:
        HTTPException: 401 if credentials are invalid.
    """
    # Find user by email
    result = await db.execute(
        select(User).where(User.email == credentials.email)
    )
    user = result.scalar_one_or_none()

    # Verify user exists and password is correct
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires,
    )

    return Token(access_token=access_token, token_type="bearer")


@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    summary="Log out current user",
    description="""
    Log out the current user session.

    Note: Since JWT tokens are stateless, this endpoint doesn't invalidate
    the token on the server side. The client should discard the token.
    For full token invalidation, implement a token blacklist.
    """,
)
async def logout(
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    """
    Log out the current user.

    This endpoint is primarily for client-side token cleanup.
    The client should discard the token after calling this endpoint.

    Args:
        current_user: The authenticated user (validates token).

    Returns:
        dict: Logout confirmation message.
    """
    return {"message": "Successfully logged out", "email": current_user.email}


# =============================================================================
# Profile Endpoint (Uses /api/me path for convenience)
# =============================================================================

# Create a separate router for /api/me endpoint
me_router = APIRouter(
    prefix="/api",
    tags=["Authentication"],
)


@me_router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Retrieve the profile of the currently authenticated user.",
)
async def get_me(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """
    Get the current authenticated user's profile.

    Args:
        current_user: The authenticated user from the JWT token.

    Returns:
        User: The user's profile data.
    """
    return current_user
