# ResearchCode Nexus

> **FAIR-compliant AI-native platform for generating, executing, validating, and publishing full-stack scientific research pipelines**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.12](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![TypeScript: 5.7](https://img.shields.io/badge/TypeScript-5.7-blue)](https://www.typescriptlang.org/)
[![Next.js: 15](https://img.shields.io/badge/Next.js-15-black)](https://nextjs.org/)
[![FastAPI: 0.115](https://img.shields.io/badge/FastAPI-0.115-green)](https://fastapi.tiangolo.com/)

## Overview

ResearchCode Nexus is an open-source, self-hosted platform that lets researchers generate, execute, validate, and publish full-stack scientific research pipelines in physics, AI, computational science, and quantum computing — all from a single natural-language prompt.

### Key Capabilities

- **Visual Multi-Agent Builder** — Drag-and-drop nodes for hypothesis research, code generation, physics simulation, results analysis, and paper writing via React Flow + LangGraph
- **Natural Language Studio** — Describe your research in plain English; receive a complete GitHub repo with code, data, Docker, LaTeX, and results dashboard
- **Full Research Lifecycle** — Real-time collaboration, sandbox execution, automatic validation, one-click GitHub push, and experiment versioning with DVC + MLflow
- **5 Production-Ready Scientific Starters** — Physics ML, Quantum VQC, Bioinformatics, Materials Science, General ML — each with domain-specific agents pre-configured
- **FAIR by Design** — Every pipeline produces versioned artifacts, provenance graphs (W3C PROV-O), CITATION.cff, codemeta.json, and arXiv-ready LaTeX skeletons

### Platform GIF Walkthrough

The following describes the key user-facing workflows in the platform:

**1. Natural Language Studio (Prompt → Pipeline)**
> The researcher opens the Studio at `/studio`, types a physics ML prompt (e.g., "develop and validate an equivariant neural network potential for water"). The platform parses the intent, extracts scientific entities (domain: computational physics, target: NequIP-style architecture), shows a preview of the suggested 5-node pipeline graph, and clicking "Run" creates the pipeline and begins execution.

**2. Visual Pipeline Builder (Drag → Connect → Configure)**
> The researcher opens `/builder`, sees the sidebar with 5 node types (Hypothesis, Code Gen, Simulator, Analyzer, Paper Writer). Dragging a node onto the canvas creates it; clicking a node opens the right-side config panel with tabs for General, Config, and I/O ports. Edges animate when data flows between nodes during execution.

**3. Real-Time Run Dashboard (Live Metrics)**
> The researcher navigates to `/pipelines/:id/runs/:runId` and watches a live metrics bar (CPU time, peak memory, duration) update as each node completes. The Node Results tab shows expandable JSON outputs per node; the Artifacts tab shows generated files with size badges.

**4. Scientific Node Execution (PyTorch / Qiskit / RDKit)**
> The Simulator node runs PyTorch training with a live progress bar showing epoch count and loss value. The Qiskit node executes a Bell state circuit and returns statevector amplitudes. The RDKit node parses a SMILES string and returns molecular properties (MW, LogP, TPSA) in under a second.

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | Next.js 15 (App Router + React 19 + PPR), TypeScript 5.7, Tailwind CSS 4, shadcn/ui, TanStack Query v5, Zustand, React Flow 12, Monaco Editor |
| Backend | FastAPI 0.115, Pydantic v2, SQLModel + Alembic, WebSockets, Celery + Redis, LangGraph + LangChain |
| AI Layer | Anthropic Claude 3.5/Opus (primary); Ollama + LiteLLM proxy (fallback) |
| Scientific | PyTorch 2.5+, SymPy 1.13+, NumPy/SciPy, Qiskit 1.2+, JAX, RDKit 2024+, LAMMPS (via ASE), Matplotlib/Plotly |
| DevOps | Docker + docker-compose, Turborepo 2.x, GitHub Actions, Gvisor sandbox |

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20.18+ (for local development)
- Python 3.12+ (for local backend development)
- Anthropic API key (or Ollama for local inference)

### 1. Clone & Configure

```bash
git clone https://github.com/your-org/researchcode-nexus.git
cd researchcode-nexus
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Launch All Services

```bash
docker compose up -d
```

Or with optional local LLM and storage:

```bash
docker compose --profile local-llm --profile storage up -d
```

### 3. Access the Platform

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Jaeger Tracing | http://localhost:16686 (with observability profile) |

## Repository Structure

```
researchcode-nexus/
├── apps/
│   ├── frontend/                    # Next.js 15 + shadcn/ui + React Flow
│   │   └── src/
│   │       ├── app/                # Pages (builder, studio, pipelines, etc.)
│   │       ├── components/        # UI components (ui/, builder/)
│   │       ├── hooks/             # useWebSocket, useCollaboration
│   │       ├── lib/              # API client, utilities
│   │       ├── stores/           # Zustand builder store
│   │       └── types/            # TypeScript types (mirrors backend schemas)
│   └── backend/                    # FastAPI + LangGraph
│       └── src/
│           ├── agents/            # 5 agent types + graph orchestrator
│           │   ├── base.py        # BaseAgent abstract class + registry
│           │   ├── graph.py      # PipelineOrchestrator (LangGraph state machine)
│           │   ├── prompt_parser.py  # Prompt → React Flow graph parser
│           │   ├── hypothesis/   # HypothesisResearcherAgent
│           │   ├── code_gen/     # CodeGeneratorAgent
│           │   ├── simulator/     # PhysicsSimulatorAgent
│           │   ├── analyzer/     # ResultsAnalyzerAgent
│           │   ├── paper_writer/ # PaperWriterAgent
│           │   ├── physics/       # PyTorch, SymPy, LAMMPS nodes
│           │   ├── quantum/       # Qiskit node
│           │   └── bioinformatics/ # RDKit, BioPython nodes
│           ├── api/routers/       # REST endpoints (pipelines, artifacts, agents, templates)
│           ├── core/              # Config (40+ env vars), security (JWT, scopes)
│           ├── models/            # SQLModel tables + database setup
│           ├── schemas/           # Pydantic request/response models
│           ├── services/          # Sandbox, storage, GitHub, approval
│           ├── templates/          # 5 scientific pipeline starters
│           └── worker/            # Celery tasks (pipeline, artifact, DVC, GitHub)
├── packages/
│   ├── shared/                    # Zod schemas, date-fns
│   ├── agents/                   # Shared LangGraph utilities
│   └── ui/                      # shadcn/ui component library
├── docker/                       # Multi-stage Dockerfiles + nginx config
├── .github/workflows/             # CI, CD, nightly test pipelines
└── docker-compose.yml            # 9-service local development setup
```

## 5 Scientific Pipeline Templates

| Template | Domain | Agents | Key Packages |
|----------|--------|--------|--------------|
| **Physics ML: Neural Network Potential** | Computational Physics | Hypothesis → PyTorch Model Gen → Training → Physical Validation → Paper | PyTorch, SymPy, ASE |
| **Quantum ML: Variational Quantum Classifier** | Quantum Computing | Hypothesis → VQC Builder → Qiskit Execution → Benchmark → Paper | Qiskit, Qiskit Aer |
| **Bioinformatics: Molecular Property Prediction** | Cheminformatics | Hypothesis → RDKit Descriptors → QSAR Training → Model Validation → Paper | RDKit, Biopython, XGBoost |
| **Materials Science: Crystal Property Prediction** | Materials Science | Hypothesis → Structure Processor → LAMMPS MD → Surrogate Model → Paper | LAMMPS, Pymatgen, scikit-learn |
| **General ML: Tabular Classification** | Machine Learning | Hypothesis → Feature Engineering → Model Ensemble → SHAP Analysis → Paper | LightGBM, XGBoost, CatBoost, Optuna |

Each template is accessible via `/api/v1/templates` and includes:
- Full React Flow graph definition (5 nodes, animated edges)
- Example input JSON
- Expected output description
- Required Python packages
- Difficulty rating and scientific fields

## Example Usage

### Natural Language Prompt → Complete Research Pipeline

```python
# Natural Language Prompt → Complete Research Pipeline
prompt = """
Develop and rigorously validate a new equivariant transformer architecture
for ab-initio quantum molecular dynamics of water at 300K, including
training on the QM9 dataset, benchmarking against DFT energy predictions,
uncertainty quantification via ensemble methods,
and ready-to-submit arXiv paper with reproducible figures.
"""
```

The platform automatically generates:

- **📁 Complete repository** — Python + JAX/JAX-ML code with `src/` structure
- **🐳 Dockerfile + docker-compose** — One-command reproducibility
- **📊 Training scripts** — PyTorch model with gradient accumulation, early stopping
- **📈 Evaluation benchmarks** — Parity plots (predicted vs DFT energy), RMSE/R² metrics
- **🔬 Physical validation** — Energy conservation check, force rotational invariance test
- **📝 LaTeX manuscript skeleton** — Title, abstract, methods, results, bibliography
- **🔄 DVC versioning** — For training data and model checkpoints
- **🏷️ CITATION.cff + codemeta.json** — For citability and discoverability

### Using the REST API

```bash
# List available templates
curl http://localhost:8000/api/v1/templates | jq '.items[].slug'

# Create a pipeline from the Physics ML template
curl -X POST http://localhost:8000/api/v1/pipelines \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"name": "Water NNP", "template_id": "starter-physics-ml"}'

# Run the pipeline (async, returns run_id)
curl -X POST http://localhost:8000/api/v1/pipelines/$ID/runs \
  -H "Authorization: Bearer $TOKEN"

# Stream live run progress via WebSocket
wscat -c ws://localhost:8000/api/v1/agents/ws/$RUN_ID
```

### Using Scientific Nodes Directly

```python
from app.agents.physics.pytorch_model import train_pytorch_model, TrainingConfig
from app.agents.physics.sympy_physics import run_sympy_physics
from app.agents.quantum.qiskit_node import qiskit_bell_state
from app.agents.bioinformatics.rdkit_node import rdkit_parse_smiles

# Train a PyTorch model
config = TrainingConfig(epochs=100, learning_rate=1e-3, batch_size=32)
result = train_pytorch_model(train_data, val_data, config, input_dim=10)

# Derive Lagrangian equations of motion
result = run_sympy_physics(
    "derive_lagrangian",
    kinetic_energy="m*v**2/2",
    potential_energy="m*g*h",
    generalized_coords=["x", "y"]
)

# Execute a Bell state on Qiskit statevector simulator
result = qiskit_bell_state(qubits=(0, 1))

# Parse SMILES and compute molecular properties
result = rdkit_parse_smiles("CCO")  # Ethanol
```

## Deployment

### Local Development

```bash
# Start all services
docker compose up -d

# View logs
docker compose logs -f backend

# Run migrations
docker compose exec backend uv run alembic upgrade head
```

### Production Deployment

```bash
# Build production images
docker build -f docker/Dockerfile.backend -t rcn-backend:latest .
docker build -f docker/Dockerfile.frontend -t rcn-frontend:latest .

# Or use the compose override with resource limits
docker compose -f docker-compose.yml -f docker/compose.prod.yml up -d
```

See [SECURITY.md](SECURITY.md) for production hardening recommendations.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, coding standards, testing strategy, and contribution guidelines.

## Citation

If you use ResearchCode Nexus in your work, please cite:

```bibtex
@software{researchcode_nexus,
  title = {ResearchCode Nexus: A FAIR-compliant AI-native research platform},
  author = {ResearchCode Nexus Contributors},
  year = {2024},
  version = {0.1.0},
  url = {https://github.com/your-org/researchcode-nexus}
}
```

## License

MIT License — see [LICENSE](LICENSE) for full text.
