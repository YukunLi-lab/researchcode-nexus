# @rcn/agents

Reusable LangGraph agent workflows for ResearchCode Nexus.

## Agents

| Agent | Node Type | Description |
|-------|-----------|-------------|
| `HypothesisResearcherAgent` | `hypothesis` | Literature search, hypothesis generation, experiment design |
| `CodeGeneratorAgent` | `code_gen` | Production-grade code with tests and docs |
| `PhysicsSimulatorAgent` | `simulator` | Auto-selects backend (PyTorch/Qiskit/LAMMPS) |
| `ResultsAnalyzerAgent` | `analyzer` | Statistical validation, uncertainty quantification |
| `PaperWriterAgent` | `paper_writer` | LaTeX manuscript generation |

## Architecture

Each agent is a LangGraph `StateGraph` with:
- Typed input/output schemas
- Tool-calling with structured JSON mode
- Human-in-the-loop approval gates
- Full provenance tracking

## Build

```bash
npm run build
```
