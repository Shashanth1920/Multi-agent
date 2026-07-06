from __future__ import annotations

import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import BaseModel, Field, field_validator

load_dotenv(override=False)


class Settings(BaseModel):
    """Application configuration."""

    # API Keys
    openai_api_key: str = Field(
        default_factory=lambda: os.getenv("OPENAI_API_KEY", ""),
        validate_default=True,
    )

    tavily_api_key: str = Field(
        default_factory=lambda: os.getenv("TAVILY_API_KEY", ""),
        validate_default=True,
    )

    # Model
    model_name: str = Field(
        default_factory=lambda: os.getenv("MODEL_NAME", "gpt-4o-mini")
    )

    # Server
    host: str = Field(default_factory=lambda: os.getenv("HOST", "0.0.0.0"))

    port: int = Field(default_factory=lambda: int(os.getenv("PORT", "8000")))

    log_level: str = Field(default_factory=lambda: os.getenv("LOG_LEVEL", "info"))

    log_dir: str = Field(default_factory=lambda: os.getenv("LOG_DIR", "logs"))

    @field_validator("openai_api_key", "tavily_api_key")
    @classmethod
    def strip_values(cls, value: str) -> str:
        return value.strip()

    def validate_openai_key(self) -> None:
        if not self.openai_api_key:
            raise ValueError("Missing OPENAI_API_KEY")

    def validate_tavily_key(self) -> None:
        if not self.tavily_api_key:
            raise ValueError("Missing TAVILY_API_KEY")


@lru_cache
def get_settings() -> Settings:
    return Settings()
