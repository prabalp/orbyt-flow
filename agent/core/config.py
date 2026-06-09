"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for the agent service."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    anthropic_api_key: str = ""
    qdrant_url: str = "http://localhost:6333"
    tavily_api_key: str = ""
    nango_secret_key: str = ""
    redis_url: str = "redis://localhost:6379"
    database_url: str = "postgresql://postgres:postgres@localhost:5432/orbyt"
    orbyt_flow_url: str = "http://localhost:8085"

    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = False


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance."""

    return Settings()
