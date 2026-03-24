"""
ResearchCode Nexus — Common Schemas

Shared Pydantic models for pagination, error responses, and webhooks.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# Generic Pagination
# =============================================================================

T = TypeVar("T")


class PaginationParams(BaseModel):
    """Standard pagination parameters."""

    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(
        default=20,
        ge=1,
        le=100,
        description="Items per page",
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""

    items: list[T]
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page")
    page_size: int = Field(..., description="Items per page")
    pages: int = Field(..., description="Total number of pages")
    has_next: bool = Field(..., description="Whether there is a next page")
    has_prev: bool = Field(..., description="Whether there is a previous page")

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        page: int,
        page_size: int,
    ) -> "PaginatedResponse[T]":
        pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
            has_next=page < pages,
            has_prev=page > 1,
        )


# =============================================================================
# Error Responses
# =============================================================================


class ErrorDetail(BaseModel):
    """Detailed error information."""

    code: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable error message")
    field: str | None = Field(default=None, description="Field that caused the error")
    detail: Any | None = Field(default=None, description="Additional error details")


class ErrorResponse(BaseModel):
    """Standard error response."""

    error: ErrorDetail
    request_id: str | None = Field(default=None, description="Request ID for debugging")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When the error occurred",
    )


class ValidationErrorResponse(ErrorResponse):
    """Validation error response with field-level details."""

    error: ErrorDetail  # Special handling for pydantic validation errors


# =============================================================================
# Success Responses
# =============================================================================


class SuccessResponse(BaseModel):
    """Generic success response with a message."""

    success: bool = True
    message: str
    data: dict[str, Any] | None = None


class CreatedResponse(BaseModel, Generic[T]):
    """201 Created response."""

    success: bool = True
    message: str = "Resource created successfully"
    item: T


class UpdatedResponse(BaseModel, Generic[T]):
    """200 OK response for updates."""

    success: bool = True
    message: str = "Resource updated successfully"
    item: T


class DeletedResponse(BaseModel):
    """200 OK response for deletions."""

    success: bool = True
    message: str = "Resource deleted successfully"


# =============================================================================
# Webhook Payloads
# =============================================================================


class PipelineCompletedWebhook(BaseModel):
    """Webhook payload when a pipeline run completes."""

    event: Literal["pipeline.completed"] = "pipeline.completed"
    pipeline_id: str
    run_id: str
    status: Literal["completed", "failed"]
    result_summary: dict[str, Any] | None = None
    artifacts: list[dict[str, Any]] | None = None
    timestamp: datetime


class GitHubPushWebhook(BaseModel):
    """Webhook payload for GitHub push events."""

    event: Literal["github.push"] = "github.push"
    repository_url: str
    branch: str
    commit_sha: str
    committer: str
    message: str | None = None


# =============================================================================
# Health Check
# =============================================================================


class HealthStatus(BaseModel):
    """Health check response."""

    status: Literal["healthy", "degraded", "unhealthy"] = "healthy"
    version: str
    environment: str
    uptime_seconds: float


class ComponentHealth(BaseModel):
    """Individual component health."""

    name: str
    status: Literal["healthy", "degraded", "unhealthy"]
    latency_ms: float | None = None
    message: str | None = None


class DetailedHealthStatus(HealthStatus):
    """Detailed health status with component breakdown."""

    components: list[ComponentHealth] = Field(default_factory=list)
    database: ComponentHealth
    redis: ComponentHealth
    sandbox: ComponentHealth


__all__ = [
    "PaginationParams",
    "PaginatedResponse",
    "ErrorDetail",
    "ErrorResponse",
    "ValidationErrorResponse",
    "SuccessResponse",
    "CreatedResponse",
    "UpdatedResponse",
    "DeletedResponse",
    "PipelineCompletedWebhook",
    "GitHubPushWebhook",
    "HealthStatus",
    "ComponentHealth",
    "DetailedHealthStatus",
]
