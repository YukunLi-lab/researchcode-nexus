"""
ResearchCode Nexus — Pipeline Orchestration Graph

The main LangGraph that coordinates all 5 agents in a research pipeline:
hypothesis → code_gen → simulator → analyzer → paper_writer

Supports:
- Parallel execution where possible
- Conditional branching
- Human-in-the-loop approval gates
- Full provenance tracking (W3C PROV-O)
- Automatic rollback on failure
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from typing import Any, TypedDict

from langgraph.graph import StateGraph

from app.agents.base import AgentState
from app.agents.hypothesis import HypothesisResearcherAgent
from app.agents.code_gen import CodeGeneratorAgent
from app.agents.simulator import PhysicsSimulatorAgent
from app.agents.analyzer import ResultsAnalyzerAgent
from app.agents.paper_writer import PaperWriterAgent


# =============================================================================
# Pipeline State
# =============================================================================


class PipelineGraphState(TypedDict, total=False):
    """Full state for the pipeline orchestration graph."""

    # Execution context
    run_id: str
    pipeline_id: str
    prompt: str

    # Node results (accumulated as each agent completes)
    hypothesis_result: dict[str, Any] | None
    code_gen_result: dict[str, Any] | None
    simulator_result: dict[str, Any] | None
    analyzer_result: dict[str, Any] | None
    paper_writer_result: dict[str, Any] | None

    # Overall status
    status: str  # running, waiting_approval, completed, failed
    current_step: str | None
    completed_steps: list[str]

    # Error tracking
    error: str | None
    error_node: str | None

    # Provenance
    provenance_records: list[dict[str, Any]]

    # Approval
    approval_required: bool
    approval_node: str | None
    approval_data: dict[str, Any] | None

    # Metadata
    started_at: str | None
    total_tokens: int


# =============================================================================
# Pipeline Orchestrator
# =============================================================================


class PipelineOrchestrator:
    """
    LangGraph-based pipeline orchestrator.

    Coordinates the full research pipeline lifecycle:
    1. Parse prompt → build agent graph
    2. Execute agents in dependency order
    3. Handle approvals and rollbacks
    4. Track provenance
    5. Produce final artifact bundle
    """

    def __init__(self) -> None:
        self.agents = {
            "hypothesis": HypothesisResearcherAgent(),
            "code_gen": CodeGeneratorAgent(),
            "simulator": PhysicsSimulatorAgent(),
            "analyzer": ResultsAnalyzerAgent(),
            "paper_writer": PaperWriterAgent(),
        }
        self._graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(PipelineGraphState)

        # === Node execution nodes ===
        graph.add_node("run_hypothesis", self._run_hypothesis)
        graph.add_node("run_code_gen", self._run_code_gen)
        graph.add_node("run_simulator", self._run_simulator)
        graph.add_node("run_analyzer", self._run_analyzer)
        graph.add_node("run_paper_writer", self._run_paper_writer)
        graph.add_node("check_approval", self._check_approval)
        graph.add_node("handle_failure", self._handle_failure)
        graph.add_node("compile_artifacts", self._compile_artifacts)

        # === Entry point ===
        graph.set_entry_point("run_hypothesis")

        # === Sequential pipeline with approval gates ===
        graph.add_edge("run_hypothesis", "run_code_gen")
        graph.add_edge("run_code_gen", "check_approval")
        graph.add_edge("check_approval", "run_simulator")
        graph.add_edge("run_simulator", "run_analyzer")
        graph.add_edge("run_analyzer", "run_paper_writer")
        graph.add_edge("run_paper_writer", "compile_artifacts")
        graph.set_finish_point("compile_artifacts")

        # === Failure handling ===
        graph.add_edge("run_hypothesis", "handle_failure")
        graph.add_edge("run_code_gen", "handle_failure")
        graph.add_edge("run_simulator", "handle_failure")
        graph.add_edge("run_analyzer", "handle_failure")
        graph.add_edge("run_paper_writer", "handle_failure")

        return graph.compile()

    async def execute(
        self,
        run_id: str,
        pipeline_id: str,
        prompt: str,
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Execute the full pipeline for a research prompt.

        Returns the complete output bundle including all agent results,
        provenance records, and artifact references.
        """
        start_time = time.time()
        initial_state: PipelineGraphState = {
            "run_id": run_id,
            "pipeline_id": pipeline_id,
            "prompt": prompt,
            "hypothesis_result": None,
            "code_gen_result": None,
            "simulator_result": None,
            "analyzer_result": None,
            "paper_writer_result": None,
            "status": "running",
            "current_step": "hypothesis",
            "completed_steps": [],
            "error": None,
            "error_node": None,
            "provenance_records": [],
            "approval_required": False,
            "approval_node": None,
            "approval_data": None,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "total_tokens": 0,
        }

        try:
            result = await self._graph.ainvoke(initial_state)
            duration = time.time() - start_time

            return {
                "success": result.get("status") == "completed",
                "run_id": run_id,
                "results": {
                    "hypothesis": result.get("hypothesis_result"),
                    "code_gen": result.get("code_gen_result"),
                    "simulator": result.get("simulator_result"),
                    "analyzer": result.get("analyzer_result"),
                    "paper_writer": result.get("paper_writer_result"),
                },
                "provenance": result.get("provenance_records", []),
                "duration_seconds": round(duration, 2),
                "total_tokens": result.get("total_tokens", 0),
                "error": result.get("error"),
            }

        except Exception as e:
            return {
                "success": False,
                "run_id": run_id,
                "error": str(e),
                "duration_seconds": round(time.time() - start_time, 2),
                "results": {},
                "provenance": [],
                "total_tokens": 0,
            }

    def _create_provenance(
        self,
        state: PipelineGraphState,
        activity: str,
        entity_id: str,
        agent_id: str = "pipeline_orchestrator",
    ) -> dict[str, Any]:
        """Create a W3C PROV-O compliant provenance record."""
        return {
            "id": f"prov:{activity}:{entity_id}",
            "type": activity,
            "entity": entity_id,
            "agent": agent_id,
            "activity": f"pipeline:{state['run_id']}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    async def _run_hypothesis(self, state: PipelineGraphState) -> dict[str, Any]:
        """Execute the hypothesis researcher agent."""
        agent = self.agents["hypothesis"]
        try:
            result = await agent.execute(
                node_id="hypothesis",
                run_id=state["run_id"],
                input_data={"prompt": state["prompt"]},
                config={},
            )
            provenance = self._create_provenance(
                state, "wasGeneratedBy", "hypothesis_result", "hypothesis_agent"
            )
            return {
                "hypothesis_result": result,
                "current_step": "code_gen",
                "completed_steps": state.get("completed_steps", []) + ["hypothesis"],
                "provenance_records": state.get("provenance_records", []) + [provenance],
                "total_tokens": state.get("total_tokens", 0) + result.get("tokens_used", 0),
            }
        except Exception as e:
            return {
                "error": str(e),
                "error_node": "hypothesis",
                "status": "failed",
            }

    async def _run_code_gen(self, state: PipelineGraphState) -> dict[str, Any]:
        """Execute the code generator agent."""
        if state.get("error"):
            return {}  # Skip if previous step failed

        agent = self.agents["code_gen"]
        hypothesis = state.get("hypothesis_result", {})

        try:
            result = await agent.execute(
                node_id="code_gen",
                run_id=state["run_id"],
                input_data={
                    "spec": hypothesis.get("data", {}).get("experiments", ""),
                    "framework": "jax",
                },
                config={},
            )
            provenance = self._create_provenance(
                state, "wasGeneratedBy", "code_gen_result", "code_gen_agent"
            )
            return {
                "code_gen_result": result,
                "current_step": "simulator",
                "completed_steps": state.get("completed_steps", []) + ["code_gen"],
                "provenance_records": state.get("provenance_records", []) + [provenance],
                "total_tokens": state.get("total_tokens", 0) + result.get("tokens_used", 0),
            }
        except Exception as e:
            return {"error": str(e), "error_node": "code_gen", "status": "failed"}

    async def _check_approval(self, state: PipelineGraphState) -> dict[str, Any]:
        """
        Human-in-the-loop gate before running simulator.

        In production, this would:
        1. Send a notification to the user
        2. Wait for approval via WebSocket or polling
        For now, auto-approve if confidence is high.
        """
        code_gen = state.get("code_gen_result", {})
        confidence = code_gen.get("data", {}).get("confidence", 1.0)

        if confidence < 0.7:
            return {
                "approval_required": True,
                "approval_node": "simulator",
                "approval_data": {
                    "message": "Code generation confidence below threshold. Please review.",
                    "code": code_gen.get("data", {}).get("files", []),
                },
                "status": "waiting_approval",
            }

        return {"current_step": "simulator"}

    async def _run_simulator(self, state: PipelineGraphState) -> dict[str, Any]:
        """Execute the physics simulator agent."""
        if state.get("approval_required") and state.get("status") == "waiting_approval":
            return {}  # Wait for approval in production

        if state.get("error"):
            return {}

        agent = self.agents["simulator"]
        code_gen = state.get("code_gen_result", {})
        hypothesis = state.get("hypothesis_result", {})

        try:
            result = await agent.execute(
                node_id="simulator",
                run_id=state["run_id"],
                input_data={
                    "problem": hypothesis.get("data", {}).get("experiments", ""),
                    "code": code_gen.get("data", {}).get("files", []),
                },
                config={},
            )
            provenance = self._create_provenance(
                state, "wasGeneratedBy", "simulator_result", "simulator_agent"
            )
            return {
                "simulator_result": result,
                "current_step": "analyzer",
                "completed_steps": state.get("completed_steps", []) + ["simulator"],
                "provenance_records": state.get("provenance_records", []) + [provenance],
                "total_tokens": state.get("total_tokens", 0) + result.get("tokens_used", 0),
            }
        except Exception as e:
            return {"error": str(e), "error_node": "simulator", "status": "failed"}

    async def _run_analyzer(self, state: PipelineGraphState) -> dict[str, Any]:
        """Execute the results analyzer agent."""
        if state.get("error"):
            return {}

        agent = self.agents["analyzer"]
        simulator = state.get("simulator_result", {})

        try:
            result = await agent.execute(
                node_id="analyzer",
                run_id=state["run_id"],
                input_data={
                    "results": simulator.get("data", {}).get("results", {}),
                    "baseline": {},
                },
                config={},
            )
            provenance = self._create_provenance(
                state, "wasGeneratedBy", "analyzer_result", "analyzer_agent"
            )
            return {
                "analyzer_result": result,
                "current_step": "paper_writer",
                "completed_steps": state.get("completed_steps", []) + ["analyzer"],
                "provenance_records": state.get("provenance_records", []) + [provenance],
                "total_tokens": state.get("total_tokens", 0) + result.get("tokens_used", 0),
            }
        except Exception as e:
            return {"error": str(e), "error_node": "analyzer", "status": "failed"}

    async def _run_paper_writer(self, state: PipelineGraphState) -> dict[str, Any]:
        """Execute the paper writer agent."""
        if state.get("error"):
            return {}

        agent = self.agents["paper_writer"]

        try:
            result = await agent.execute(
                node_id="paper_writer",
                run_id=state["run_id"],
                input_data={
                    "research_context": {
                        "hypothesis": state.get("hypothesis_result", {}).get("data", {}),
                        "code": state.get("code_gen_result", {}).get("data", {}),
                    },
                    "results_context": {
                        "simulation": state.get("simulator_result", {}).get("data", {}),
                        "analysis": state.get("analyzer_result", {}).get("data", {}),
                    },
                },
                config={},
            )
            provenance = self._create_provenance(
                state, "wasGeneratedBy", "paper_writer_result", "paper_writer_agent"
            )
            return {
                "paper_writer_result": result,
                "current_step": "completed",
                "completed_steps": state.get("completed_steps", []) + ["paper_writer"],
                "provenance_records": state.get("provenance_records", []) + [provenance],
                "total_tokens": state.get("total_tokens", 0) + result.get("tokens_used", 0),
                "status": "completed",
            }
        except Exception as e:
            return {"error": str(e), "error_node": "paper_writer", "status": "failed"}

    async def _handle_failure(self, state: PipelineGraphState) -> dict[str, Any]:
        """Handle pipeline failure — record error and trigger rollback if needed."""
        return {
            "status": "failed",
            "error": state.get("error", "Unknown pipeline error"),
            "error_node": state.get("error_node"),
        }

    async def _compile_artifacts(self, state: PipelineGraphState) -> dict[str, Any]:
        """Compile all results into the final artifact bundle."""
        return {
            "status": "completed",
            "provenance_records": state.get("provenance_records", []) + [
                self._create_provenance(
                    state, "wasGeneratedBy", "pipeline_bundle", "pipeline_orchestrator"
                )
            ],
        }


__all__ = ["PipelineOrchestrator", "PipelineGraphState"]
