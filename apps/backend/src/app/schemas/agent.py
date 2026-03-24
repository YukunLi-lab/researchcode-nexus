"""
ResearchCode Nexus — Agent Schemas

Pydantic v2 models for agent-related API requests and responses,
including the LangGraph state types serialized for the API.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


# =============================================================================
# Agent Types
# =============================================================================


class AgentType(str, Literal):
    HYPOTHESIS = "hypothesis"
    CODE_GEN = "code_gen"
    SIMULATOR = "simulator"
    ANALYZER = "analyzer"
    PAPER_WRITER = "paper_writer"


class AgentStatus(str, Literal):
    IDLE = "idle"
    THINKING = "thinking"
    RUNNING = "running"
    WAITING_APPROVAL = "waiting_approval"
    COMPLETED = "completed"
    FAILED = "failed"


# =============================================================================
# Agent Execution Request / Response
# =============================================================================


class AgentExecutionRequest(BaseModel):
    """Execute a single agent node with the given input."""

    node_id: str = Field(..., description="AgentNode ID")
    pipeline_run_id: str = Field(..., description="Parent pipeline run ID")
    input_data: dict[str, Any] = Field(
        default_factory=dict,
        description="Input data to pass to the agent",
    )
    stream: bool = Field(
        default=False,
        description="Whether to stream output via WebSocket",
    )


class AgentExecutionResponse(BaseModel):
    """Response from a single agent execution."""

    run_id: str
    node_id: str
    status: AgentStatus
    output: dict[str, Any] | None = None
    error: str | None = None
    tokens_used: int | None = None
    duration_seconds: float | None = None


class AgentStreamEvent(BaseModel):
    """WebSocket stream event from an agent."""

    event_type: Literal[
        "token", "status", "progress", "approval_required", "complete", "error"
    ] = Field(..., description="Type of stream event")
    data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# =============================================================================
# Natural Language Prompt
# =============================================================================


class ResearchPrompt(BaseModel):
    """Parsed natural language research prompt."""

    raw_prompt: str = Field(..., description="Original user prompt")
    domain: Literal[
        "physics", "ai", "quantum", "computational", "general"
    ] | None = Field(default=None, description="Inferred research domain")
    intent: list[str] = Field(
        default_factory=list,
        description="Inferred user intents",
    )
    entities: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Extracted scientific entities",
    )
    suggested_nodes: list[str] = Field(
        default_factory=list,
        description="Suggested agent node types to include",
    )
    suggested_settings: dict[str, Any] = Field(
        default_factory=dict,
        description="Suggested pipeline settings",
    )


class ResearchPromptRequest(BaseModel):
    """Request to parse a natural language research prompt."""

    prompt: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        description="Natural language research prompt",
    )
    generate_pipeline: bool = Field(
        default=True,
        description="Whether to auto-generate a pipeline graph",
    )


class ResearchPromptResponse(BaseModel):
    """Response with parsed prompt and optional pipeline graph."""

    parsed: ResearchPrompt
    pipeline_graph: dict[str, Any] | None = Field(
        default=None,
        description="Auto-generated pipeline graph if requested",
    )


# =============================================================================
# Agent State (for debugging / monitoring)
# =============================================================================


class AgentStateSnapshot(BaseModel):
    """Snapshot of a LangGraph agent state at a point in time."""

    run_id: str
    node_id: str
    agent_type: AgentType
    status: AgentStatus

    # Current state fields
    current_step: str | None = None
    input_data: dict[str, Any] = Field(default_factory=dict)
    output_data: dict[str, Any] | None = None
    messages: list[dict[str, Any]] = Field(default_factory=list)

    # Timing
    started_at: datetime | None = None
    last_updated_at: datetime | None = None

    # Progress
    total_steps: int | None = None
    completed_steps: int = 0


class ApprovalRequest(BaseModel):
    """Request for human approval at an agent gate."""

    run_id: str
    node_id: str
    approval_type: Literal["continue", "modify", "cancel"]
    message: str | None = None
    suggested_modifications: dict[str, Any] | None = None


class ApprovalResponse(BaseModel):
    """Response to an approval request."""

    request_id: str
    approved: bool
    modifications: dict[str, Any] | None = None
    comment: str | None = None


# =============================================================================
# Tool Definitions (for LangGraph tool calling)
# =============================================================================


class ToolDefinition(BaseModel):
    """Definition of a tool available to agents."""

    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    parameters: dict[str, Any] = Field(
        default_factory=dict,
        description="JSON Schema for tool parameters",
    )
    is_visible: bool = Field(default=True)


__all__ = [
    "AgentType",
    "AgentStatus",
    "AgentExecutionRequest",
    "AgentExecutionResponse",
    "AgentStreamEvent",
    "ResearchPrompt",
    "ResearchPromptRequest",
    "ResearchPromptResponse",
    "AgentStateSnapshot",
    "ApprovalRequest",
    "ApprovalResponse",
    "ToolDefinition",
]
