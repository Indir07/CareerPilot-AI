"""Application configuration loaded from environment variables and YAML files."""

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application settings backed by environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application
    app_name: str = "CareerPilot AI"
    app_env: str = "development"
    app_version: str = "0.1.0"
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    backend_cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:8501", "http://127.0.0.1:8501"]
    )
    profile_config_path: str = "config/profile.default.yaml"

    # Database
    postgres_user: str = "careerpilot"
    postgres_password: str = "change_me_local_dev_password"
    postgres_db: str = "careerpilot"
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    database_url: str | None = None

    # Redis
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_url: str | None = None

    # LLM & Embeddings (used in Phase 3/4)
    llm_provider: str = "openrouter"
    openrouter_api_key: SecretStr | None = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    llm_model: str = "meta-llama/llama-3.1-8b-instruct:free"
    embedding_provider: str = "sentence-transformers"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Optional job board APIs (used in Phase 2)
    adzuna_app_id: str | None = None
    adzuna_app_key: SecretStr | None = None
    adzuna_country: str = "gb"

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        """Accept either a comma-separated string or a list of origins."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        if isinstance(value, list):
            return [str(origin).strip() for origin in value if str(origin).strip()]
        return ["http://localhost:8501"]

    @property
    def effective_database_url(self) -> str:
        """Return explicit DATABASE_URL or assemble one from PostgreSQL fields."""
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+psycopg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def effective_redis_url(self) -> str:
        """Return explicit REDIS_URL or assemble one from Redis fields."""
        if self.redis_url:
            return self.redis_url
        return f"redis://{self.redis_host}:{self.redis_port}/0"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()


def load_profile_config(config_path: str | None = None) -> dict[str, Any]:
    """Load configurable user profile, preferences, and scoring weights from YAML."""
    settings = get_settings()
    raw_path = Path(config_path or settings.profile_config_path)

    if not raw_path.is_absolute():
        # Resolve relative to repository root (two levels above backend/app/core) or cwd
        candidate_cwd = Path.cwd() / raw_path
        candidate_repo = Path(__file__).resolve().parents[3] / raw_path
        resolved_path = candidate_cwd if candidate_cwd.exists() else candidate_repo
    else:
        resolved_path = raw_path

    if not resolved_path.exists():
        return {}

    with resolved_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError("Profile configuration file must contain a YAML mapping.")
    return data
