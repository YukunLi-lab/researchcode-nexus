"""
ResearchCode Nexus — Pipeline Schemas

Pydantic v2 models for pipeline-related API requests and responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, ConfigDict


# =============================================================================
# Pipeline Schemas
# =============================================================================


class PipelineBase(BaseModel):
    """Base pipeline schema with common fields."""

    name: str = Field(..., min_length=1, max_length=255, description="Pipeline name")
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="Pipeline description",
    )
    settings: dict[str, Any] | None = Field(
        default=None,
        description="Pipeline execution settings",
    )


class PipelineCreate(PipelineBase):
    """Request schema for creating a pipeline."""

    template_id: str | None = Field(
        default=None,
        description="Optional template to base this pipeline on",
    )
    graph_definition: dict[str, Any] | None = Field(
        default=None,
        description="Initial graph definition (for visual builder)",
    )


class PipelineUpdate(BaseModel):
    """Request schema for updating a pipeline."""

    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=2000)
    status: Literal["draft", "paused"] | None = None
    graph_definition: dict[str, Any] | None = None
    settings: dict[str, Any] | None = None


class PipelineRead(PipelineBase):
    """Response schema for a pipeline."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    owner_id: str | None = None
    template_id: str | None = None
    github_repo_url: str | None = None
    github_commit_sha: str | None = None
    provenance_root_id: str | None = None
    created_at: datetime
    updated_at: datetime | None = None


class PipelineDetailRead(PipelineRead):
    """Response schema with full node details."""

    nodes: list["AgentNodeRead"] = []
    runs: list["PipelineRunSummary"] = []


class PipelineListRead(BaseModel):
    """Paginated list response for pipelines."""

    items: list[PipelineRead]
    total: int
    page: int
    page_size: int
    pages: int


# =============================================================================
# Agent Node Schemas
# =============================================================================


class AgentNodeBase(BaseModel):
    """Base agent node schema."""

    node_type: str = Field(..., description="Node type: hypothesis, code_gen, simulator, analyzer, paper_writer")
    label: str = Field(..., min_length=1, max_length=255)
    position_x: float | None = None
    position_y: float | None = None
    config: dict[str, Any] | None = Field(default=None)
    input_ports: list[dict[str, Any]] | None = None
    output_ports: list[dict[str, Any]] | None = None
    condition: str | None = Field(default=None, max_length=500)


class AgentNodeCreate(AgentNodeBase):
    """Request schema for creating an agent node."""

    pipeline_id: str


class AgentNodeUpdate(BaseModel):
    """Request schema for updating an agent node."""

    label: str | None = None
    position_x: float | None = None
    position_y: float | None = None
    config: dict[str, Any] | None = None
    input_ports: list[dict[str, Any]] | None = None
    output_ports: list[dict[str, Any]] | None = None
    condition: str | None = None
    status: str | None = None


class AgentNodeRead(AgentNodeBase):
    """Response schema for an agent node."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    pipeline_id: str
    status: str
    last_run_id: str | None = None
    last_output: dict[str, Any] | None = None
    created_at: datetime
    updated_at: datetime | None = None


# =============================================================================
# Pipeline Run Schemas
# =============================================================================


class PipelineRunCreate(BaseModel):
    """Request schema for starting a pipeline run."""

    pipeline_id: str
    prompt: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Natural language research prompt",
    )
    settings: dict[str, Any] | None = Field(
        default=None,
        description="Run-specific settings overriding pipeline defaults",
    )


class PipelineRunUpdate(BaseModel):
    """Request schema for updating a run (e.g., cancel)."""

    status: Literal["cancelled", "paused"] | None = None


class PipelineRunSummary(BaseModel):
    """Summary of a pipeline run."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    pipeline_id: str
    status: str
    started_at: datetime | None = None
    completed_at: datetime | None = None
    triggered_by: str | None = None
    result_summary: dict[str, Any] | None = None
    metrics: dict[str, Any] | None = None


class PipelineRunRead(PipelineRunSummary):
    """Full pipeline run response."""

    prompt_snapshot: str | None = None
    error_message: str | None = None
    cpu_seconds: float | None = None
    memory_mb_max: float | None = None
    node_runs: list["PipelineRunNodeRead"] = []
    artifacts: list["ArtifactRead"] = []


class PipelineRunNodeRead(BaseModel):
    """Response schema for a node run within a pipeline run."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    run_id: str
    node_id: str
    status: str
    started_at: datetime | None = None
    completed_at: datetime | None = None
    output: dict[str, Any] | None = None
    error_message: str | None = None
    tokens_used: int | None = None


# =============================================================================
# Re-export with forward references resolved
# =============================================================================

ArtifactRead: "ArtifactRead"  # noqa: F821


__all__ = [
    "PipelineBase",
    "PipelineCreate",
    "PipelineUpdate",
    "PipelineRead",
    "PipelineDetailRead",
    "PipelineListRead",
    "AgentNodeBase",
    "AgentNodeCreate",
    "AgentNodeUpdate",
    "AgentNodeRead",
    "PipelineRunCreate",
    "PipelineRunUpdate",
    "PipelineRunSummary",
    "PipelineRunRead",
    "PipelineRunNodeRead",
]
