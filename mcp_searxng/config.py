from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings, read from environment variables or a .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    searxng_url: str = "http://localhost:8080"
    searxng_timeout: float = Field(default=10.0, gt=0)
    # e.g. "en", "de-DE"; empty means let SearXNG decide
    searxng_language: str = ""
    # 0 = off, 1 = moderate, 2 = strict; None uses the instance default
    searxng_safesearch: int | None = Field(default=None, ge=0, le=2)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"


settings = Settings()
