"""Application settings loaded from environment variables and .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings. Secrets are read from the environment or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "BidaBida"
    app_version: str = "0.1.0"
    env: Literal["development", "staging", "production"] = Field(
        default="development", validation_alias="APP_ENV"
    )
    log_level: str = "INFO"
    secret_key: SecretStr = Field(default_factory=lambda: SecretStr("dev-only-change-me"))
    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://127.0.0.1:8000"]
    )

    # Limits
    rate_limit_per_minute: int = 60
    max_upload_mb: int = 10
    max_pages: int = 50
    max_tokens_per_request: int = 20_000
    max_model_calls_per_request: int = 5
    session_ttl_minutes: int = 30

    # LongCat (primary)
    longcat_api_key: SecretStr | None = None
    longcat_base_url: str = "https://api.longcat.chat"
    longcat_model: str = "LongCat-2.6-Flash-Preview"

    # DeepSeek (fallback)
    deepseek_api_key: SecretStr | None = None
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-flash"

    # LangSmith
    langsmith_api_key: SecretStr | None = None
    langsmith_project: str = "bidabida"
    langsmith_tracing: bool = False

    # OpenTelemetry
    otel_exporter_otlp_endpoint: str | None = None
    otel_exporter_otlp_headers: str | None = None

    # Paths
    data_dir: Path = Path("data")
    snapshot_dir: Path = Path("data/snapshots")
    rule_dir: Path = Path("data/rules")
    sqlite_path: Path = Path("data/bidabida.sqlite3")
    cache_dir: Path = Path("data/cache")

    # UI
    enable_gradio: bool = False
    gradio_port: int = 7860

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @property
    def is_production(self) -> bool:
        return self.env == "production"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached settings instance."""
    return Settings()
