"""
ResearchCode Nexus — Code Generator Agent

LangGraph agent that produces production-grade code with:
- Type hints (strict Python typing)
- Inline documentation
- Unit tests (pytest)
- Dockerfile + requirements.txt
"""

from __future__ import annotations

import json
import time
from typing import Any

from langgraph.graph import StateGraph

from app.agents.base import AgentState, BaseAgent, register_agent


@register_agent
class CodeGeneratorAgent(BaseAgent):
    """Agent that generates production-grade Python/JAX code."""

    agent_type = "code_gen"
    description = (
        "Code Generator — produces production-grade code with type hints, "
        "tests, inline docs, and Docker configuration"
    )

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)

        graph.add_node("understand_spec", self._understand_spec)
        graph.add_node("generate_core", self._generate_core)
        graph.add_node("generate_tests", self._generate_tests)
        graph.add_node("generate_docker", self._generate_docker)
        graph.add_node("format_output", self._format_output)

        graph.set_entry_point("understand_spec")
        graph.add_edge("understand_spec", "generate_core")
        graph.add_edge("generate_core", "generate_tests")
        graph.add_edge("generate_tests", "generate_docker")
        graph.add_edge("generate_docker", "format_output")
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
            result = await self._generate_all(
                spec=input_data.get("spec", ""),
                language=input_data.get("language", "python"),
                framework=input_data.get("framework", "jax"),
            )

            return {
                "success": True,
                "data": result,
                "tokens_used": result.get("tokens_used", 0),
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

    async def _generate_all(
        self,
        spec: str,
        language: str = "python",
        framework: str = "jax",
    ) -> dict[str, Any]:
        """Generate all code artifacts."""
        code = await self._call_llm(
            system=f"""You are an expert {language} programmer.
Generate production-grade code following these requirements:
1. STRICT type hints on ALL functions and class methods
2. Google-style docstrings with Args/Returns/Raises
3. Input validation using Pydantic or assert statements
4. Error handling with specific exception types
5. Logging for debugging
6. Seed control for deterministic results
7. Configuration via environment variables or config files

Output a JSON object with this structure:
{{
  "filename": "example.py",
  "code": "... full code here ...",
  "exports": ["function_or_class names exported"],
  "dependencies": ["numpy", "jax"],
  "description": "brief description"
}}""",
            user=f"Generate code for: {spec}\nFramework: {framework}",
        )

        tests = await self._call_llm(
            system=f"""You are an expert test engineer writing pytest tests.
Generate comprehensive unit tests following these requirements:
1. Use pytest fixtures for setup/teardown
2. Test both success and failure cases
3. Mock external dependencies
4. Include docstrings describing what is tested
5. Use parametrize for multiple test cases
6. Add type: ignore comments sparingly

Output a JSON object:
{{
  "filename": "test_example.py",
  "code": "... full test code ...",
  "coverage_targets": ["function_a", "function_b"]
}}""",
            user=f"Generate tests for:\n{json.dumps(code, indent=2)}",
        )

        dockerfile = await self._call_llm(
            system="""You are a DevOps engineer.
Generate a production-ready Dockerfile for the given code project.
Requirements:
1. Multi-stage build (deps → builder → production)
2. Use specific version tags, not 'latest'
3. Non-root user
4. Health check
5. Proper env var handling
6. Minimal image size (python:slim or distroless)

Output JSON:
{
  "filename": "Dockerfile",
  "code": "... full Dockerfile ..."
}""",
            user=f"Generate Dockerfile for:\n{json.dumps(code, indent=2)}",
        )

        requirements = self._generate_requirements(code, tests)

        return {
            "files": [
                code,
                tests,
                dockerfile,
                requirements,
            ],
            "tokens_used": 0,
        }

    async def _understand_spec(self, state: AgentState) -> dict[str, Any]:
        return {"result": {"spec": state.get("prompt", "")}}

    async def _generate_core(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _generate_tests(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _generate_docker(self, state: AgentState) -> dict[str, Any]:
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
            return json.loads(text)
        except json.JSONDecodeError:
            return {"filename": "output.py", "code": text, "description": "Generated code"}

    def _generate_requirements(self, code: dict, tests: dict) -> dict[str, Any]:
        deps = set(code.get("dependencies", [])) | {"pytest", "pytest-asyncio"}
        return {
            "filename": "requirements.txt",
            "code": "\n".join(sorted(deps)),
            "description": "Python dependencies",
        }


__all__ = ["CodeGeneratorAgent"]
