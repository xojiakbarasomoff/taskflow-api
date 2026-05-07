"""Application settings, loaded from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration. Values are loaded from a `.env` file or env vars."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    PROJECT_NAME: str = "TaskFlow API"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: Literal["dev", "test", "staging", "production"] = "dev"
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./taskflow.db",
        description="Async SQLAlchemy database URL.",
    )

    # JWT
    JWT_SECRET_KEY: str = Field(
        default="dev-secret-change-me",
        min_length=8,
        description="Secret key used to sign JWTs.",
    )
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    BACKEND_CORS_ORIGINS: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8000"]
    )

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        """Reject sync drivers — we require async drivers everywhere."""
        if v.startswith("postgresql://"):
            raise ValueError(
                "DATABASE_URL must use the async driver. "
                "Use 'postgresql+asyncpg://' instead of 'postgresql://'."
            )
        return v

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance — loaded once per process."""
    return Settings()


settings = get_settings()
