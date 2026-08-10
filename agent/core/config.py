"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for the agent service."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    gemini_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("GEMINI_API_KEY", "GOOGLE_API_KEY"),
    )
    llm_model: str = Field(
        default="gemini-2.5-flash",
        validation_alias=AliasChoices("LLM_MODEL", "GEMINI_MODEL"),
    )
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
