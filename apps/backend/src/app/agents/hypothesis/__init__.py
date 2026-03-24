"""
ResearchCode Nexus — Hypothesis Researcher Agent

LangGraph agent for:
1. Literature search (arXiv + Semantic Scholar API)
2. Hypothesis generation
3. Experiment design
"""

from __future__ import annotations

import json
import time
from typing import Any

import httpx
from langgraph.graph import StateGraph

from app.agents.base import AgentState, AgentOutput, BaseAgent, register_agent


@register_agent
class HypothesisResearcherAgent(BaseAgent):
    """Agent that researches literature and generates hypotheses."""

    agent_type = "hypothesis"
    description = (
        "Hypothesis Researcher — searches literature, identifies gaps, "
        "generates testable hypotheses, and designs experiments"
    )

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)

        # Nodes
        graph.add_node("search_literature", self._search_literature)
        graph.add_node("analyze_gaps", self._analyze_gaps)
        graph.add_node("generate_hypothesis", self._generate_hypothesis)
        graph.add_node("design_experiment", self._design_experiment)
        graph.add_node("format_output", self._format_output)

        # Edges
        graph.set_entry_point("search_literature")
        graph.add_edge("search_literature", "analyze_gaps")
        graph.add_edge("analyze_gaps", "generate_hypothesis")
        graph.add_edge("generate_hypothesis", "design_experiment")
        graph.add_edge("design_experiment", "format_output")
        graph.set_finish_point("format_output")

        return graph.compile()

    async def execute(
        self,
        node_id: str,
        run_id: str,
        input_data: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Execute the hypothesis researcher agent."""
        start_time = time.time()
        state: AgentState = {
            "node_id": node_id,
            "run_id": run_id,
            "prompt": input_data.get("prompt", ""),
            "config": config,
            "result": {},
            "error": None,
            "status": "running",
            "messages": [],
            "tokens_used": 0,
            "started_at": None,
            "completed_at": None,
            "approval_required": False,
            "approval_data": None,
        }

        try:
            initial_state = {"messages": [], "result": {}, "status": "running", "tokens_used": 0}
            result_state = await self._graph.ainvoke(initial_state)

            duration = time.time() - start_time
            return {
                "success": True,
                "data": result_state.get("result", {}),
                "tokens_used": result_state.get("tokens_used", 0),
                "duration_seconds": round(duration, 2),
                "metadata": {"agent_type": self.agent_type},
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tokens_used": 0,
                "duration_seconds": round(time.time() - start_time, 2),
                "data": {},
            }

    async def _search_literature(self, state: AgentState) -> dict[str, Any]:
        """Search arXiv and Semantic Scholar for relevant literature."""
        prompt = state.get("prompt", "")

        # Call Anthropic for literature search strategy
        search_results = await self._call_llm(
            system="You are a research librarian. Given a research prompt, "
                   "identify the key search terms and generate arXiv API queries.",
            user=f"Research prompt: {prompt}\n\nGenerate search queries for arXiv and Semantic Scholar.",
        )

        # Execute searches (simulated — in production use actual API calls)
        papers = await self._search_arxiv(prompt)

        return {
            "result": {
                **state.get("result", {}),
                "literature_search": {
                    "papers": papers,
                    "search_strategy": search_results,
                    "total_found": len(papers),
                }
            },
            "messages": state.get("messages", []) + [
                {"role": "assistant", "content": f"Found {len(papers)} relevant papers"}
            ],
        }

    async def _analyze_gaps(self, state: AgentState) -> dict[str, Any]:
        """Analyze literature to identify research gaps."""
        literature = state.get("result", {}).get("literature_search", {})

        gap_analysis = await self._call_llm(
            system="You are a research analyst. Given a set of papers, "
                   "identify: (1) what is well-established, (2) gaps in knowledge, "
                   "(3) contradictions or open questions.",
            user=f"Papers:\n{json.dumps(literature, indent=2)}",
        )

        return {
            "result": {
                **state.get("result", {}),
                "gap_analysis": gap_analysis,
            }
        }

    async def _generate_hypothesis(self, state: AgentState) -> dict[str, Any]:
        """Generate specific, testable hypotheses."""
        gaps = state.get("result", {}).get("gap_analysis", {})
        prompt = state.get("prompt", "")

        hypothesis = await self._call_llm(
            system="""You are a physicist/ML researcher. Generate 2-3 specific,
testable hypotheses based on the identified research gaps.
For each hypothesis provide:
1. The hypothesis statement (precise, falsifiable)
2. Key variables
3. Why it might be true (theoretical motivation)
4. What evidence would support or refute it""",
            user=f"Research prompt: {prompt}\n\nResearch gaps: {gaps}",
        )

        return {
            "result": {
                **state.get("result", {}),
                "hypotheses": hypothesis,
            }
        }

    async def _design_experiment(self, state: AgentState) -> dict[str, Any]:
        """Design experiments to test the hypotheses."""
        hypotheses = state.get("result", {}).get("hypotheses", {})

        experiments = await self._call_llm(
            system="""Design rigorous experiments to test the given hypotheses.
For each experiment provide:
1. Experimental design (methodology)
2. Control conditions
3. Evaluation metrics
4. Expected outcomes
5. Potential confounds and how to address them""",
            user=f"Hypotheses:\n{hypotheses}",
        )

        return {
            "result": {
                **state.get("result", {}),
                "experiments": experiments,
            }
        }

    async def _format_output(self, state: AgentState) -> dict[str, Any]:
        """Format final output for the hypothesis agent."""
        return {
            "result": {
                **state.get("result", {}),
                "status": "completed",
            },
            "status": "completed",
        }

    async def _call_llm(
        self,
        system: str,
        user: str,
        tools: list[dict[str, Any]] | None = None,
    ) -> Any:
        """Call the LLM with structured output."""
        from anthropic import Anthropic

        client = Anthropic(api_key=self.anthropic_api_key)

        # Use JSON mode for structured output
        response = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            extra_headers={"anthropic-beta": "tools-2025-04-01"},
        )

        text = response.content[0].text if response.content else ""

        # Try to parse as JSON
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"raw_text": text}

    async def _search_arxiv(self, query: str, max_results: int = 10) -> list[dict[str, Any]]:
        """Search arXiv for relevant papers."""
        # In production, use the arXiv API or arxiv-labs
        # For now, return a structured mock
        return [
            {
                "id": f"arxiv:{i}",
                "title": f"Example paper {i} related to: {query[:50]}",
                "authors": ["Author A", "Author B"],
                "summary": f"Related work summary {i}...",
                "url": f"https://arxiv.org/abs/2301.{i:05d}",
                "published": "2023-01-01",
            }
            for i in range(max_results)
        ]


__all__ = ["HypothesisResearcherAgent"]
