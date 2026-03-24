"""
ResearchCode Nexus — Prompt Parser

Parses natural language research prompts into structured components
and auto-generates pipeline graphs.
"""

from __future__ import annotations

import json
from typing import Any

from app.agents.base import BaseAgent
from app.schemas.agent import ResearchPrompt


class PromptParser:
    """Uses an LLM to parse natural language research prompts."""

    def __init__(self) -> None:
        from app.core.config import settings

        self.anthropic_api_key = settings.anthropic_api_key
        self.model = settings.anthropic_model
        self.max_tokens = settings.anthropic_max_tokens

    async def parse(
        self,
        prompt: str,
        user_id: str | None = None,
    ) -> ResearchPrompt:
        """
        Parse a natural language prompt into structured components.

        Extracts:
        - Research domain (physics, AI, quantum, computational, general)
        - User intent (multiple intents possible)
        - Scientific entities mentioned
        - Suggested agent nodes
        - Suggested configuration
        """
        from anthropic import Anthropic

        client = Anthropic(api_key=self.anthropic_api_key)

        system = """You are an expert research assistant analyzing scientific research prompts.
Parse the user prompt and extract:
1. research_domain: physics | ai | quantum | computational | general
2. intents: list of what the user wants (e.g., "train_model", "run_simulation", "write_paper")
3. entities: list of scientific entities (molecules, materials, algorithms, etc.)
4. suggested_nodes: which agents are needed (hypothesis, code_gen, simulator, analyzer, paper_writer)
5. suggested_settings: key configuration (temperature, model size, etc.)

Return ONLY valid JSON matching this schema:
{
  "domain": "...",
  "intents": [...],
  "entities": [{"name": "...", "type": "..."}],
  "suggested_nodes": ["hypothesis", "code_gen", "simulator"],
  "suggested_settings": {}
}

If the prompt is ambiguous, make reasonable inferences."""

        response = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )

        text = response.content[0].text if response.content else "{}"
        try:
            parsed_data = json.loads(text)
        except json.JSONDecodeError:
            parsed_data = {"domain": "general", "intents": [], "entities": [], "suggested_nodes": [], "suggested_settings": {}}

        return ResearchPrompt(
            raw_prompt=prompt,
            domain=parsed_data.get("domain", "general"),
            intent=parsed_data.get("intents", []),
            entities=parsed_data.get("entities", []),
            suggested_nodes=parsed_data.get("suggested_nodes", []),
            suggested_settings=parsed_data.get("suggested_settings", {}),
        )

    async def generate_pipeline_graph(
        self,
        parsed: ResearchPrompt,
    ) -> dict[str, Any]:
        """
        Auto-generate a React Flow pipeline graph from parsed prompt.

        Returns a graph definition compatible with the visual builder.
        """
        from anthropic import Anthropic

        client = Anthropic(api_key=self.anthropic_api_key)

        response = client.messages.create(
            model=self.model,
            max_tokens=4096,
            system="""You are a pipeline designer. Generate a React Flow compatible graph definition.
The graph has nodes connected by edges.

Node format: { id, type, data: { label, nodeType, config }, position: { x, y } }
Edge format: { id, source, target, sourceHandle, targetHandle }

Node types:
- "hypothesis" — HypothesisResearcherAgent
- "code_gen" — CodeGeneratorAgent
- "simulator" — PhysicsSimulatorAgent
- "analyzer" — ResultsAnalyzerAgent
- "paper_writer" — PaperWriterAgent

Return JSON:
{
  "nodes": [...],
  "edges": [...],
  "viewport": { "x": 0, "y": 0, "zoom": 1 }
}""",
            messages=[{
                "role": "user",
                "content": f"Generate a pipeline graph for:\n"
                           f"Domain: {parsed.domain}\n"
                           f"Intents: {parsed.intent}\n"
                           f"Entities: {parsed.entities}\n"
                           f"Suggested nodes: {parsed.suggested_nodes}",
            }],
        )

        text = response.content[0].text if response.content else "{}"
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {"nodes": [], "edges": [], "viewport": {"x": 0, "y": 0, "zoom": 1}}


__all__ = ["PromptParser"]
