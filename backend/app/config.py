"""Application settings loaded from environment variables (or a .env file)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="BB_", extra="ignore")

    app_name: str = "Budget Buddy API"
    # PostgreSQL in production / docker-compose; SQLite is only a local fallback.
    database_url: str = "sqlite:///./budget_buddy.db"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    # Idle sessions expire after this many minutes (UC-003 alternative flow).
    access_token_expire_minutes: int = 30
    # Comma-separated list of allowed frontend origins.
    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
