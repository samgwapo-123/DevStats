"""Application configuration, loaded from environment or ``backend/.env``."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    """Settings shared by the API and its integrations."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    env: str = "development"
    frontend_url: str = "http://localhost:3000"
    github_app_client_id: str | None = None
    github_app_client_secret: str | None = None
    oauth_redirect_uri: str = "http://localhost:3000/api/auth/callback"
    github_public_token: str | None = None
    database_url: str | None = None
    redis_url: str | None = None
    token_encryption_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Return one cached settings instance for the process."""
    return Settings()
