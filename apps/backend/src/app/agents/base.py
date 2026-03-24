"""
ResearchCode Nexus — Base Agent

Abstract base class for all LangGraph-powered research agents.
All agents share: structured output, tool calling, provenance tracking,
human-in-the-loop gates, and token usage monitoring.
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, TypedDict

from pydantic import BaseModel, Field

from app.core.config import settings


# =============================================================================
# Agent State
# =============================================================================


class AgentState(TypedDict, total=False):
    """Base state for all LangGraph agents."""

    # Input
    node_id: str
    run_id: str
    prompt: str
    config: dict[str, Any]

    # Output (accumulated)
    result: dict[str, Any]
    error: str | None

    # Metadata
    status: str  # idle, thinking, running, waiting_approval, completed, failed
    messages: list[dict[str, Any]]  # conversation history
    tokens_used: int
    started_at: str | None
    completed_at: str | None

    # Approval gate
    approval_required: bool
    approval_data: dict[str, Any] | None


# =============================================================================
# Structured Output Models
# =============================================================================


class AgentOutput(BaseModel):
    """Base model for structured agent output."""

    success: bool = True
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    tokens_used: int = 0
    duration_seconds: float = 0.0
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


# =============================================================================
# Base Agent
# =============================================================================


class BaseAgent(ABC):
    """
    Abstract base class for all research agents.

    Each agent:
    1. Has a LangGraph StateGraph defining its workflow
    2. Uses structured JSON output + tool calling
    3. Tracks provenance for FAIR compliance
    4. Supports human-in-the-loop approval gates
    5. Reports token usage and duration
    """

    agent_type: str = "base"
    description: str = "Base agent"

    def __init__(self) -> None:
        self.anthropic_api_key = settings.anthropic_api_key
        self.model = settings.anthropic_model
        self.max_tokens = settings.anthropic_max_tokens
        self._graph = self._build_graph()

    @abstractmethod
    def _build_graph(self) -> Any:
        """Build the LangGraph StateGraph for this agent."""
        ...

    @abstractmethod
    async def execute(
        self,
        node_id: str,
        run_id: str,
        input_data: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Execute the agent with the given input.

        Returns a dict with: success, data, error, tokens_used, duration_seconds.
        """
        ...

    def _make_system_prompt(self) -> str:
        """Build the system prompt for this agent."""
        return f"""You are {self.description} operating within ResearchCode Nexus.

Your role: {self.description}

You MUST:
1. Output valid JSON matching the expected schema
2. Use tool calls when appropriate
3. Be precise, rigorous, and scientifically accurate
4. Include confidence levels with your assessments
5. Flag uncertainty explicitly rather than guessing

Provenance: All your outputs are tracked for reproducibility.
"""

    def _format_duration(self, start: float) -> float:
        """Calculate duration in seconds."""
        return round(time.time() - start, 2)


# =============================================================================
# Agent Registry
# =============================================================================

_AGENT_REGISTRY: dict[str, type[BaseAgent]] = {}


def register_agent(agent_cls: type[BaseAgent]) -> type[BaseAgent]:
    """Decorator to register an agent in the global registry."""
    _AGENT_REGISTRY[agent_cls.agent_type] = agent_cls
    return agent_cls


def get_agent_by_type(agent_type: str) -> BaseAgent:
    """Get an agent instance by its type string."""
    if agent_type not in _AGENT_REGISTRY:
        raise ValueError(f"Unknown agent type: {agent_type}")
    return _AGENT_REGISTRY[agent_type]()


def list_agent_types() -> list[str]:
    """List all registered agent types."""
    return list(_AGENT_REGISTRY.keys())


__all__ = [
    "AgentState",
    "AgentOutput",
    "BaseAgent",
    "register_agent",
    "get_agent_by_type",
    "list_agent_types",
]
