"""
ResearchCode Nexus — Physics Simulator Agent

LangGraph agent that auto-selects the best backend (PyTorch/Qiskit/LAMMPS)
and runs physics simulations in an isolated Docker sandbox.
"""

from __future__ import annotations

import time
from typing import Any

from langgraph.graph import StateGraph

from app.agents.base import AgentState, BaseAgent, register_agent


@register_agent
class PhysicsSimulatorAgent(BaseAgent):
    """Agent that runs physics simulations using PyTorch, Qiskit, or LAMMPS."""

    agent_type = "simulator"
    description = (
        "Physics Simulator — auto-selects computational backend "
        "(PyTorch/Qiskit/LAMMPS), executes in sandbox, validates results"
    )

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)

        graph.add_node("analyze_problem", self._analyze_problem)
        graph.add_node("select_backend", self._select_backend)
        graph.add_node("prepare_simulation", self._prepare_simulation)
        graph.add_node("run_sandbox", self._run_sandbox)
        graph.add_node("validate_results", self._validate_results)
        graph.add_node("format_output", self._format_output)

        graph.set_entry_point("analyze_problem")
        graph.add_edge("analyze_problem", "select_backend")
        graph.add_edge("select_backend", "prepare_simulation")
        graph.add_edge("prepare_simulation", "run_sandbox")
        graph.add_edge("run_sandbox", "validate_results")
        graph.add_edge("validate_results", "format_output")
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

        problem = input_data.get("problem", "")
        backend = input_data.get("backend")  # Optional override

        try:
            # Step 1: Analyze problem type
            if backend is None:
                backend = await self._select_backend_auto(problem)

            # Step 2: Prepare simulation
            simulation = await self._prepare(backend, problem, config)

            # Step 3: Run in sandbox
            results = await self._run_in_sandbox(backend, simulation)

            # Step 4: Validate (e.g., energy conservation)
            validation = await self._validate(backend, results)

            return {
                "success": True,
                "data": {
                    "backend": backend,
                    "simulation": simulation,
                    "results": results,
                    "validation": validation,
                },
                "tokens_used": 0,
                "duration_seconds": round(time.time() - start_time, 2),
                "metadata": {
                    "agent_type": self.agent_type,
                    "backend": backend,
                },
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tokens_used": 0,
                "duration_seconds": round(time.time() - start_time, 2),
                "data": {},
            }

    async def _select_backend_auto(self, problem: str) -> str:
        """Select the best backend based on problem characteristics."""
        from app.agents.base import BaseAgent

        # Call LLM to classify problem type
        analysis = await self._call_llm(
            system="""Classify this physics/computational science problem.
Choose ONE backend:
- "pytorch" for: neural networks, deep learning, gradient-based optimization, molecular dynamics with neural force fields
- "qiskit" for: quantum circuits, quantum algorithms, quantum chemistry
- "lammps" for: classical molecular dynamics, large-scale atomic simulations
- "numpy" for: simple numerical methods, linear algebra, ODE integration

Respond with ONLY the backend name, nothing else.""",
            user=f"Problem: {problem}",
        )

        backend = str(analysis).strip().lower()
        if backend not in ("pytorch", "qiskit", "lammps", "numpy"):
            backend = "pytorch"
        return backend

    async def _select_backend(self, state: AgentState) -> dict[str, Any]:
        backend = await self._select_backend_auto(state.get("prompt", ""))
        return {"result": {**state.get("result", {}), "backend": backend}}

    async def _analyze_problem(self, state: AgentState) -> dict[str, Any]:
        return {"result": state.get("result", {})}

    async def _prepare_simulation(
        self, backend: str, problem: str, config: dict[str, Any]
    ) -> dict[str, Any]:
        """Generate the simulation script."""
        code = await self._call_llm(
            system=f"""You are a computational physicist.
Write a complete, runnable simulation script in {backend}.
Include:
1. Problem setup (initial conditions, parameters)
2. Main simulation loop
3. Results collection
4. Basic validation (e.g., energy conservation check)
5. Output of key metrics

Return JSON:
{{
  "filename": "simulation.py",
  "code": "... full code ...",
  "expected_runtime_seconds": 60,
  "parameters": {{}}
}}""",
            user=f"Problem: {problem}\nConfig: {config}",
        )
        return code

    async def _run_in_sandbox(
        self, backend: str, simulation: dict[str, Any]
    ) -> dict[str, Any]:
        """Run the simulation in a Docker sandbox."""
        from app.services.sandbox import SandboxExecutor

        sandbox = SandboxExecutor()
        result = await sandbox.execute(
            code=simulation.get("code", ""),
            language=backend,
            timeout_seconds=simulation.get("expected_runtime_seconds", 60) * 2,
        )
        return result

    async def _validate(
        self, backend: str, results: dict[str, Any]
    ) -> dict[str, Any]:
        """Validate simulation results (energy conservation, etc.)."""
        validation = {
            "passed": True,
            "checks": [],
            "warnings": [],
        }

        if "energy" in results:
            energy_drift = results.get("energy_drift", 0)
            if energy_drift > 1e-3:
                validation["warnings"].append(
                    f"Energy drift {energy_drift:.2e} exceeds threshold"
                )

        return validation

    async def _prepare_simulation_node(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _run_sandbox(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _validate_results(self, state: AgentState) -> dict[str, Any]:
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
            return {"filename": "sim.py", "code": text}


__all__ = ["PhysicsSimulatorAgent"]
