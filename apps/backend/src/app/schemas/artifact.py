"""
ResearchCode Nexus — Artifact Schemas
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ArtifactBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    artifact_type: Literal[
        "model", "dataset", "code", "results", "paper", "figure", "checkpoint", "other"
    ] = Field(..., description="Type of artifact")
    tags: list[str] | None = Field(default=None)
    metadata: dict[str, Any] | None = None


class ArtifactCreate(ArtifactBase):
    run_id: str | None = Field(default=None, description="Associated pipeline run")


class ArtifactUpdate(BaseModel):
    description: str | None = None
    tags: list[str] | None = None
    metadata: dict[str, Any] | None = None


class ArtifactRead(ArtifactBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    version: str
    dvc_checksum: str | None = None
    storage_path: str | None = None
    storage_url: str | None = None
    size_bytes: int | None = None
    mime_type: str | None = None
    content_hash: str | None = None
    run_id: str | None = None
    created_at: datetime
    updated_at: datetime | None = None


class ArtifactListRead(BaseModel):
    items: list[ArtifactRead]
    total: int
    page: int
    page_size: int


class ArtifactDownloadUrl(BaseModel):
    """Pre-signed download URL for an artifact."""

    artifact_id: str
    download_url: str
    expires_in_seconds: int = 3600


__all__ = [
    "ArtifactBase",
    "ArtifactCreate",
    "ArtifactUpdate",
    "ArtifactRead",
    "ArtifactListRead",
    "ArtifactDownloadUrl",
]
