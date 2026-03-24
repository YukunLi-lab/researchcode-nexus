"""
ResearchCode Nexus — Paper Writer Agent

LangGraph agent that generates complete arXiv-ready LaTeX manuscripts:
- Title, abstract, introduction
- Related work
- Methods
- Results with figures
- Discussion and conclusion
- References (BibTeX)
- Supplementary materials
"""

from __future__ import annotations

import time
from typing import Any

from langgraph.graph import StateGraph

from app.agents.base import AgentState, BaseAgent, register_agent


@register_agent
class PaperWriterAgent(BaseAgent):
    """Agent that writes complete scientific manuscripts in LaTeX."""

    agent_type = "paper_writer"
    description = (
        "Paper Writer — generates complete arXiv-ready LaTeX manuscripts "
        "with figures, bibliography, and supplementary materials"
    )

    def _build_graph(self) -> StateGraph:
        graph = StateGraph(AgentState)

        graph.add_node("parse_context", self._parse_context)
        graph.add_node("write_introduction", self._write_introduction)
        graph.add_node("write_methods", self._write_methods)
        graph.add_node("write_results", self._write_results)
        graph.add_node("write_discussion", self._write_discussion)
        graph.add_node("generate_figures", self._generate_figures)
        graph.add_node("compile_bibliography", self._compile_bibliography)
        graph.add_node("format_latex", self._format_latex)
        graph.add_node("generate_citation", self._generate_citation)

        graph.set_entry_point("parse_context")
        graph.add_edge("parse_context", "write_introduction")
        graph.add_edge("write_introduction", "write_methods")
        graph.add_edge("write_methods", "write_results")
        graph.add_edge("write_results", "write_discussion")
        graph.add_edge("write_discussion", "generate_figures")
        graph.add_edge("generate_figures", "compile_bibliography")
        graph.add_edge("compile_bibliography", "format_latex")
        graph.add_edge("format_latex", "generate_citation")
        graph.set_finish_point("generate_citation")

        return graph.compile()

    async def execute(
        self,
        node_id: str,
        run_id: str,
        input_data: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        start_time = time.time()

        research_context = input_data.get("research_context", {})
        results_context = input_data.get("results_context", {})

        try:
            latex_doc = await self._write_full_paper(research_context, results_context, config)
            citation = await self._generate_citation_file(latex_doc)

            return {
                "success": True,
                "data": {
                    "main_tex": latex_doc.get("main_tex", ""),
                    "figures": latex_doc.get("figures", []),
                    "bibtex": latex_doc.get("bibtex", ""),
                    "citation_cff": citation,
                },
                "tokens_used": 0,
                "duration_seconds": round(time.time() - start_time, 2),
                "metadata": {
                    "agent_type": self.agent_type,
                    "word_count": latex_doc.get("word_count", 0),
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

    async def _write_full_paper(
        self,
        research_context: dict[str, Any],
        results_context: dict[str, Any],
        config: dict[str, Any],
    ) -> dict[str, Any]:
        """Write the complete LaTeX manuscript."""
        sections = []

        # Title and abstract
        title = await self._write_section(
            "title_abstract",
            research_context,
            "Write the title and abstract for this paper. "
            "The abstract should be 150-250 words, covering: motivation, "
            "problem, approach, results, and impact. "
            "Return JSON: {\"title\": \"...\", \"abstract\": \"...\"}",
        )
        sections.append(title)

        # Introduction
        intro = await self._write_section(
            "introduction",
            research_context,
            "Write a rigorous scientific introduction covering: "
            "1) Context and motivation, "
            "2) Gap in current knowledge, "
            "3) This paper's contributions (be specific), "
            "4) Paper structure overview. "
            "Use formal academic language. 800-1200 words.",
        )
        sections.append(intro)

        # Methods
        methods = await self._write_section(
            "methods",
            research_context | results_context,
            "Write the methods section. "
            "Include: problem formulation, algorithm/approach details, "
            "experimental setup, baseline methods, evaluation metrics. "
            "Be precise enough for reproducibility.",
        )
        sections.append(methods)

        # Results
        results = await self._write_section(
            "results",
            results_context,
            "Write the results section. "
            "Include: quantitative results with statistical significance, "
            "comparison with baselines, ablation study findings, "
            "error bars and uncertainty where applicable. "
            "Cite tables and figures appropriately.",
        )
        sections.append(results)

        # Discussion
        discussion = await self._write_section(
            "discussion",
            research_context | results_context,
            "Write the discussion section covering: "
            "1) Interpretation of main findings, "
            "2) Comparison with related work, "
            "3) Limitations and threats to validity, "
            "4) Practical implications, "
            "5) Future work directions.",
        )
        sections.append(discussion)

        # Compile full document
        full_tex = self._assemble_latex(sections, title)
        bibtex = await self._generate_bibtex(research_context)

        return {
            "sections": sections,
            "main_tex": full_tex,
            "bibtex": bibtex,
            "word_count": sum(s.get("word_count", 0) for s in sections),
        }

    async def _write_section(
        self, section_type: str, context: dict[str, Any], instructions: str
    ) -> dict[str, Any]:
        """Write a single section of the paper."""
        latex = await self._call_llm(
            system=f"""You are an expert scientific writer writing {section_type} section.
Output ONLY LaTeX code (no markdown). Use:
- \\section{{...}}, \\subsection{{...}}
- \\begin{{figure}} for figures (with \\caption and \\label)
- \\begin{{table}} for tables
- \\ref{{fig:...}}, \\ref{{tab:...}} for cross-references
- Proper math mode with $...$ or $$...$$
{instructions}""",
            user=f"Context:\n{context}",
        )
        return {
            "type": section_type,
            "latex": latex,
            "word_count": len(latex.split()) * 0.75,  # Rough estimate
        }

    async def _generate_figures(self, context: dict[str, Any]) -> dict[str, Any]:
        """Generate Python code for publication-quality figures."""
        code = await self._call_llm(
            system="""Generate Plotly/Matplotlib Python code for publication-quality figures.
Requirements:
- 300 DPI minimum, PDF output
- Colorblind-safe palette (use viridis, plasma, or ColorBrewer)
- Font: 10pt minimum, use serif for text
- Proper units on axes
- Clear legends

Return JSON:
{
  "figures": [
    {
      "filename": "fig_main_results.py",
      "code": "... python code ...",
      "description": "Main results comparison plot",
      "generated_files": ["fig_main_results.pdf", "fig_main_results.png"]
    }
  ]
}""",
            user=f"Results: {context}",
        )
        return code

    async def _compile_bibliography(self, context: dict[str, Any]) -> dict[str, Any]:
        """Compile BibTeX bibliography from cited papers."""
        return await self._call_llm(
            system="""Generate BibTeX entries for all citations in this paper.
Use proper formatting following the style used in top venues (NeurIPS, ICML, Nature, etc.).
Include: authors, title, year, venue, URL/DOI if available.

Return JSON:
{
  "bibtex": "... all BibTeX entries ..."
}""",
            user=f"Paper sections: {context}",
        )

    async def _format_latex(self, full_doc: str) -> dict[str, Any]:
        """Apply consistent formatting and check for LaTeX issues."""
        return await self._call_llm(
            system="""You are a LaTeX formatter. Given a LaTeX document:
1. Fix any syntax issues
2. Ensure consistent formatting
3. Add \\clearpage before major sections if missing
4. Ensure figure placement hints [h!] or [t!]
5. Verify bibliography compiles
6. Return the cleaned document

Return JSON:
{
  "document": "... full LaTeX document ...",
  "issues_fixed": [...],
  "compile_commands": ["pdflatex main.tex", "bibtex main", "pdflatex main.tex"]
}""",
            user=f"Document:\n{full_doc}",
        )

    async def _generate_citation(self, context: dict[str, Any]) -> dict[str, Any]:
        """Generate CITATION.cff for Zenodo/GitHub."""
        return await self._call_llm(
            system="""Generate a CITATION.cff (Citation File Format) for this software/paper.
See: https://citation-file-format.github.io/
Include: authors, title, version, DOI placeholder, repository URL.

Return JSON:
{
  "citation_cff": "... full CITATION.cff content ...",
  "codemeta_json": "... codemeta.json content ..."
}""",
            user=f"Context: {context}",
        )

    def _assemble_latex(self, sections: list[dict], title: dict) -> str:
        """Assemble all sections into a complete LaTeX document."""
        # This would assemble the full document from sections
        # For now, return a placeholder structure
        return "\\documentclass{article}\n\\begin{document}\n% Paper content assembled here\n\\end{document}"

    async def _generate_citation_file(self, latex_doc: dict) -> dict[str, Any]:
        return {
            "citation_cff": "# CITATION.cff placeholder",
            "codemeta_json": "{}",
        }

    async def _parse_context(self, state: AgentState) -> dict[str, Any]:
        return {"result": state.get("result", {})}

    async def _write_introduction(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _write_methods(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _write_results(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _write_discussion(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _generate_figures(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _compile_bibliography(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _format_latex(self, state: AgentState) -> dict[str, Any]:
        return {}

    async def _generate_citation(self, state: AgentState) -> dict[str, Any]:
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


__all__ = ["PaperWriterAgent"]
