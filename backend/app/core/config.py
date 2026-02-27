"""Application configuration loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SentimentScope API"
    env: str = "development"
    api_prefix: str = "/api/v1"
    database_url: str = "postgresql+asyncpg://sentimax:sentimax@postgres:5432/sentimax"
    redis_url: str = "redis://redis:6379/0"
    cors_origins: list[str] = ["*"]
    model_cache_dir: str = "/tmp/models"
    request_rate_limit: str = "20/minute"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
