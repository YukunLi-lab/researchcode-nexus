"""
ResearchCode Nexus — Application Settings
Pydantic v2 settings management with environment variable validation.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, model_validator
from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


# =============================================================================
# Settings
# =============================================================================


class Settings(BaseSettings):
    """
    Application-wide settings loaded from environment variables.

    All values are optional with sensible defaults — the .env.example file
    provides the full list with descriptions.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        validate_default=True,
    )

    # -------------------------------------------------------------------------
    # Application
    # -------------------------------------------------------------------------
    app_name: str = "ResearchCode Nexus"
    app_version: str = "0.1.0"
    debug: bool = Field(default=False, validation_alias="DEBUG")
    environment: Literal["development", "production", "test"] = Field(
        default="development",
        validation_alias="NODE_ENV",
    )
    api_prefix: str = "/api/v1"

    # -------------------------------------------------------------------------
    # Database
    # -------------------------------------------------------------------------
    database_url: Annotated[str, Field(validation_alias="DATABASE_URL")] = (
        "sqlite+aiosqlite:///./data/researchcode_nexus.db"
    )

    # -------------------------------------------------------------------------
    # Redis / Celery
    # -------------------------------------------------------------------------
    redis_url: Annotated[str, Field(validation_alias="REDIS_URL")] = (
        "redis://localhost:6379/0"
    )
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None

    @model_validator(mode="after")
    def _set_celery_broker(self) -> Settings:
        if self.celery_broker_url is None:
            self.celery_broker_url = self.redis_url
        if self.celery_result_backend is None:
            self.celery_result_backend = self.redis_url
        return self

    # -------------------------------------------------------------------------
    # Anthropic / AI Layer
    # -------------------------------------------------------------------------
    anthropic_api_key: Annotated[str | None, Field(validation_alias="ANTHROPIC_API_KEY")] = (
        None
    )
    anthropic_model: str = Field(
        default="claude-3-5-sonnet-20241022",
        validation_alias="ANTHROPIC_MODEL",
    )
    anthropic_max_tokens: int = Field(
        default=8192,
        validation_alias="ANTHROPIC_MAX_TOKENS",
    )

    # Ollama (local LLM fallback)
    ollama_base_url: Annotated[str, Field(validation_alias="OLLAMA_BASE_URL")] = (
        "http://localhost:11434"
    )
    ollama_model: str = Field(default="llama3.2", validation_alias="OLLAMA_MODEL")
    ollama_enabled: bool = Field(default=False, validation_alias="OLLAMA_ENABLED")

    # LiteLLM Proxy
    litellm_base_url: Annotated[str | None, Field(validation_alias="LITELLM_BASE_URL")] = (
        None
    )
    litellm_api_key: Annotated[str | None, Field(validation_alias="LITELLM_API_KEY")] = (
        None
    )
    litellm_enabled: bool = Field(default=False, validation_alias="LITELLM_ENABLED")

    # -------------------------------------------------------------------------
    # GitHub Integration
    # -------------------------------------------------------------------------
    github_token: Annotated[str | None, Field(validation_alias="GITHUB_TOKEN")] = None
    github_app_id: Annotated[int | None, Field(validation_alias="GITHUB_APP_ID")] = None
    github_app_private_key: Annotated[str | None, Field(validation_alias="GITHUB_APP_PRIVATE_KEY")] = None
    github_webhook_secret: Annotated[str | None, Field(validation_alias="GITHUB_WEBHOOK_SECRET")] = None

    # OAuth
    github_client_id: Annotated[str | None, Field(validation_alias="GITHUB_CLIENT_ID")] = None
    github_client_secret: Annotated[str | None, Field(validation_alias="GITHUB_CLIENT_SECRET")] = None

    # -------------------------------------------------------------------------
    # Authentication
    # -------------------------------------------------------------------------
    nextauth_secret: Annotated[str | None, Field(validation_alias="NEXTAUTH_SECRET")] = None
    nextauth_url: Annotated[str, Field(validation_alias="NEXTAUTH_URL")] = (
        "http://localhost:3000"
    )
    session_secret: Annotated[str | None, Field(validation_alias="SESSION_SECRET")] = None

    @model_validator(mode="after")
    def _validate_secrets(self) -> Settings:
        if self.environment == "production":
            if not self.nextauth_secret or len(self.nextauth_secret) < 32:
                raise ValueError("NEXTAUTH_SECRET must be at least 32 characters in production")
        return self

    # -------------------------------------------------------------------------
    # Storage / Artifacts
    # -------------------------------------------------------------------------
    s3_bucket: str = Field(default="researchcode-nexus-artifacts", validation_alias="S3_BUCKET")
    s3_endpoint: Annotated[str | None, Field(validation_alias="S3_ENDPOINT")] = None
    s3_access_key: Annotated[str | None, Field(validation_alias="S3_ACCESS_KEY")] = None
    s3_secret_key: Annotated[str | None, Field(validation_alias="S3_SECRET_KEY")] = None
    s3_region: str = Field(default="us-east-1", validation_alias="S3_REGION")
    dvc_remote_url: Annotated[str | None, Field(validation_alias="DVC_REMOTE_URL")] = None

    # -------------------------------------------------------------------------
    # Sandbox / Execution
    # -------------------------------------------------------------------------
    sandbox_enabled: bool = Field(default=True, validation_alias="SANDBOX_ENABLED")
    sandbox_cpu_limit: int = Field(default=4, validation_alias="SANDBOX_CPU_LIMIT")
    sandbox_memory_limit: str = Field(default="16g", validation_alias="SANDBOX_MEMORY_LIMIT")
    sandbox_timeout_seconds: int = Field(
        default=3600,
        validation_alias="SANDBOX_TIMEOUT_SECONDS",
    )
    sandbox_network_enabled: bool = Field(
        default=False,
        validation_alias="SANDBOX_NETWORK_ENABLED",
    )
    docker_host: Annotated[str | None, Field(validation_alias="DOCKER_HOST")] = None
    docker_registry: str = Field(default="docker.io", validation_alias="DOCKER_REGISTRY")

    # -------------------------------------------------------------------------
    # Observability
    # -------------------------------------------------------------------------
    otel_service_name: str = Field(
        default="researchcode-nexus-backend",
        validation_alias="OTEL_SERVICE_NAME",
    )
    otel_exporter_otlp_endpoint: Annotated[str | None, Field(validation_alias="OTEL_EXPORTER_OTLP_ENDPOINT")] = (
        None
    )
    otel_traces_sampler: str = Field(
        default="parentbased_traceidratio",
        validation_alias="OTEL_TRACES_SAMPLER",
    )
    otel_traces_sampler_arg: float = Field(
        default=0.1,
        validation_alias="OTEL_TRACES_SAMPLER_ARG",
    )
    sentry_dsn: Annotated[str | None, Field(validation_alias="SENTRY_DSN")] = None

    # -------------------------------------------------------------------------
    # Rate Limiting
    # -------------------------------------------------------------------------
    rate_limit_requests: int = Field(
        default=100,
        validation_alias="RATE_LIMIT_REQUESTS",
    )
    rate_limit_window_ms: int = Field(
        default=60000,
        validation_alias="RATE_LIMIT_WINDOW_MS",
    )

    # -------------------------------------------------------------------------
    # CORS
    # -------------------------------------------------------------------------
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:3001"],
        validation_alias="CORS_ORIGINS",
    )

    @model_validator(mode="after")
    def _parse_cors_origins(self) -> Settings:
        # CORS_ORIGINS can be comma-separated string or JSON array
        if isinstance(self.cors_origins, str):
            self.cors_origins = [o.strip() for o in self.cors_origins.split(",") if o.strip()]
        return self

    # -------------------------------------------------------------------------
    # Feature Flags
    # -------------------------------------------------------------------------
    feature_collaboration_enabled: bool = Field(
        default=True,
        validation_alias="FEATURE_COLLABORATION_ENABLED",
    )
    feature_dvc_tracking_enabled: bool = Field(
        default=True,
        validation_alias="FEATURE_DVC_TRACKING_ENABLED",
    )
    feature_arxiv_sync_enabled: bool = Field(
        default=True,
        validation_alias="FEATURE_ARXIV_SYNC_ENABLED",
    )
    feature_publication_enabled: bool = Field(
        default=True,
        validation_alias="FEATURE_PUBLICATION_ENABLED",
    )

    # -------------------------------------------------------------------------
    # Paths
    # -------------------------------------------------------------------------
    @property
    def data_dir(self) -> Path:
        path = Path("./data")
        path.mkdir(exist_ok=True)
        return path

    @property
    def templates_dir(self) -> Path:
        return Path("../../templates").resolve()

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


# =============================================================================
# Singleton
# =============================================================================

settings = Settings()


# =============================================================================
# Type aliases
# =============================================================================

__all__ = ["settings", "Settings"]
