# =============================================================================
# Application Configuration Module
# =============================================================================
# This module handles all application configuration using Pydantic Settings.
# It loads configuration from environment variables and .env file, providing
# type-safe access to all configuration values throughout the application.
#
# Usage:
#   from app.config import settings
#   print(settings.DATABASE_URL)
#
# Configuration is loaded once at startup and cached for performance.
# =============================================================================

from functools import lru_cache
from typing import List, Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    This class uses Pydantic Settings to automatically load and validate
    configuration from environment variables and .env file. All settings
    are typed and validated at startup.

    Attributes:
        DATABASE_URL: PostgreSQL connection string for Supabase
        SECRET_KEY: Secret key for JWT token signing
        ALGORITHM: Algorithm used for JWT encoding (default: HS256)
        ACCESS_TOKEN_EXPIRE_MINUTES: JWT token expiration time in minutes
        GEMINI_API_KEY: Google Gemini API key for AI features
        ENVIRONMENT: Current environment (development/staging/production)
        DEBUG: Enable debug mode
        API_V1_PREFIX: Prefix for all API routes
        CORS_ORIGINS: Allowed origins for CORS
    """

    # -------------------------------------------------------------------------
    # Database Configuration
    # -------------------------------------------------------------------------
    DATABASE_URL: str
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None

    # -------------------------------------------------------------------------
    # Security Configuration
    # -------------------------------------------------------------------------
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours

    # -------------------------------------------------------------------------
    # AI Configuration
    # -------------------------------------------------------------------------
    GEMINI_API_KEY: Optional[str] = None

    # -------------------------------------------------------------------------
    # Application Settings
    # -------------------------------------------------------------------------
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"

    # CORS settings - comma-separated string that will be parsed into a list
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8080"

    # -------------------------------------------------------------------------
    # Logging Configuration
    # -------------------------------------------------------------------------
    LOG_LEVEL: str = "INFO"

    # -------------------------------------------------------------------------
    # Pydantic Settings Configuration
    # -------------------------------------------------------------------------
    model_config = SettingsConfigDict(
        # Load from .env file in the backend directory
        env_file=".env",
        env_file_encoding="utf-8",
        # Environment variables are case-insensitive
        case_sensitive=False,
        # Allow extra fields from environment
        extra="ignore"
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """
        Parse CORS_ORIGINS string into a list of allowed origins.

        Returns:
            List of allowed origin URLs for CORS configuration.
        """
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings.

    This function uses LRU cache to ensure settings are loaded only once
    from environment variables, improving performance by avoiding repeated
    file I/O and parsing.

    Returns:
        Settings: Cached application settings instance.

    Example:
        >>> settings = get_settings()
        >>> print(settings.DATABASE_URL)
    """
    return Settings()


# Create a global settings instance for easy import
# Usage: from app.config import settings
settings = get_settings()
