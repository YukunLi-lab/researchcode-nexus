"""
ResearchCode Nexus — Results Analyzer Agent

LangGraph agent for statistical validation, uncertainty quantification,
ablation studies, and visualization generation.
"""

from __future__ import annotations

import time
from typing import Any

from langgraph.graph import StateGraph

from app.agents.base import AgentState, BaseAgent, register_agent


@register_agent
class ResultsAnalyzerAgent(BaseAgent):
    """Agent that analyzes simulation/results with statistical rigor."""

    agent_type = "analyzer"
    description = (
        "Results Analyzer — statistical validation, uncertainty quantification, "
        "ablation studies, error analysis, and publication-quality visualization"
    )

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)

        graph.add_node("load_results", self._load_results)
        graph.add_node("statistical_tests", self._statistical_tests)
        graph.add_node("uncertainty_quantification", self._uncertainty_quantification)
        graph.add_node("ablation_study", self._ablation_study)
        graph.add_node("generate_visualizations", self._generate_visualizations)
        graph.add_node("format_output", self._format_output)

        graph.set_entry_point("load_results")
        graph.add_edge("load_results", "statistical_tests")
        graph.add_edge("statistical_tests", "uncertainty_quantification")
        graph.add_edge("uncertainty_quantification", "ablation_study")
        graph.add_edge("ablation_study", "generate_visualizations")
        graph.add_edge("generate_visualizations", "format_output")
        graph.set_finish_point("format_output")

        return graph.compile()

    async def execute(
        self,
        node_id: str,
        run_id: str,
        input_data: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        start_time = time.time()

        try:
            results = input_data.get("results", {})
            baseline = input_data.get("baseline", {})

            # Statistical tests
            stats = await self._statistical_analysis(results, baseline)

            # Uncertainty quantification
            uq = await self._uncertainty_analysis(results)

            # Ablation study
            ablations = await self._ablation_analysis(results, config)

            # Visualizations
            viz = await self._generate_plots(results, stats, uq)

            return {
                "success": True,
                "data": {
                    "statistics": stats,
                    "uncertainty": uq,
                    "ablations": ablations,
                    "visualizations": viz,
                },
                "tokens_used": 0,
                "duration_seconds": round(time.time() - start_time, 2),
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

    async def _statistical_analysis(
        self, results: dict[str, Any], baseline: dict[str, Any]
    ) -> dict[str, Any]:
        """Perform statistical tests (t-test, ANOVA, etc.)."""
        analysis = await self._call_llm(
            system="""You are a computational scientist specializing in statistical analysis.
Given experimental results and optional baseline data, perform:
1. Descriptive statistics (mean, std, median, IQR)
2. Statistical significance tests (t-test for 2 groups, ANOVA for >2)
3. Effect sizes (Cohen's d)
4. 95% confidence intervals
5. Normality tests (Shapiro-Wilk)

Return JSON:
{
  "descriptive": {...},
  "tests": [...],
  "effect_sizes": {...},
  "confidence_intervals": {...},
  "normality": {...}
}""",
            user=f"Results: {results}\nBaseline: {baseline}",
        )
        return analysis

    async def _uncertainty_analysis(self, results: dict[str, Any]) -> dict[str, Any]:
        """Monte Carlo / bootstrap uncertainty quantification."""
        return await self._call_llm(
            system="""You are an uncertainty quantification expert.
Given results with uncertainties, compute:
1. Propagation of uncertainties through calculations
2. Monte Carlo confidence intervals
3. Sensitivity analysis (which parameters contribute most to uncertainty)
4. Report in standard scientific notation

Return JSON:
{
  "total_uncertainty": {...},
  "contributors": [...],
  "confidence_level": 0.95
}""",
            user=f"Results: {results}",
        )

    async def _ablation_analysis(
        self, results: dict[str, Any], config: dict[str, Any]
    ) -> dict[str, Any]:
        """Perform ablation study analysis."""
        return await self._call_llm(
            system="""You are a ML/Physics researcher analyzing ablation studies.
Given full results and configuration, identify:
1. Which components/parameters contribute most to performance
2. Diminishing returns analysis
3. Interaction effects between components
4. Recommendations for which ablations to include in paper

Return JSON:
{
  "ablation_results": [...],
  "key_findings": [...],
  "recommendations": [...]
}""",
            user=f"Results: {results}\nConfig: {config}",
        )

    async def _generate_plots(
        self, results: dict[str, Any], stats: dict, uq: dict
    ) -> dict[str, Any]:
        """Generate Plotly/Matplotlib visualization code."""
        plots = await self._call_llm(
            system="""You are a data visualization expert.
Generate publication-quality Plotly/Matplotlib visualization code.
Requirements:
1. Use a clean, accessible color palette (colorblind-safe)
2. Proper axis labels with units
3. Legends with clear descriptions
4. Save as both PNG (300 DPI) and PDF
5. Include uncertainty bands where applicable

Return JSON array of plots:
[
  {
    "filename": "plot_results.py",
    "code": "... python code ...",
    "description": "Main results comparison",
    "figure_type": "line" | "bar" | "scatter" | "heatmap"
  }
]""",
            user=f"Results: {results}\nStatistics: {stats}\nUncertainty: {uq}",
        )
        return plots

    async def _load_results(self, state: AgentState) -> dict[str, Any]:
        return {"result": state.get("result", {})}

    async def _statistical_tests(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _uncertainty_quantification(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _ablation_study(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _generate_visualizations(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _format_output(self, state: AgentState) -> dict[str, Any]:
        return {"result": {**state.get("result", {}), "status": "completed"}, "status": "completed"}

    async def _call_llm(self, system: str, user: str) -> Any:
        from anthropic import Anthropic

        client = Anthropic(api_key=self.anthropic_api_key)
        response = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        text = response.content[0].text if response.content else ""
        try:
            import json
            return json.loads(text)
        except Exception:
            return {"raw_text": text}


__all__ = ["ResultsAnalyzerAgent"]
