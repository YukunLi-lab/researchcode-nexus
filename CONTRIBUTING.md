# Contributing to ResearchCode Nexus

Welcome! We're excited that you want to contribute to **ResearchCode Nexus** — a FAIR-compliant AI-native research platform. This guide covers everything you need to set up your development environment, understand our standards, and ship high-quality code.

---

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Development Setup](#development-setup)
3. [Repository Architecture](#repository-architecture)
4. [Coding Standards](#coding-standards)
5. [Testing Strategy](#testing-strategy)
6. [Documentation](#documentation)
7. [Git Workflow](#git-workflow)
8. [Pull Request Process](#pull-request-process)
9. [Reporting Issues](#reporting-issues)

---

## Code of Conduct

By participating, you agree to uphold our community standards:

- **Be respectful** — Treat everyone with dignity
- **Be inclusive** — Welcome diverse perspectives
- **Be constructive** — Give and accept feedback gracefully
- **Be collaborative** — We build better science together

---

## Development Setup

### Prerequisites

| Tool | Minimum Version | Install |
|------|----------------|---------|
| Node.js | 20.18.0 | [nodejs.org](https://nodejs.org/) |
| npm | 10.9.0 | Comes with Node.js |
| Python | 3.12 | [python.org](https://www.python.org/) |
| Docker | 24.0 | [docker.com](https://www.docker.com/) |
| Git | 2.40+ | [git-scm.com](https://git-scm.com/) |

### 1. Fork & Clone

```bash
# Fork on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/researchcode-nexus.git
cd researchcode-nexus

# Add upstream remote
git remote add upstream https://github.com/original-org/researchcode-nexus.git
```

### 2. Environment Variables

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and set required variables:
# - ANTHROPIC_API_KEY (required for AI features)
# - GITHUB_TOKEN (for GitHub integration)
# - NEXTAUTH_SECRET (generate with: openssl rand -base64 32)
```

### 3. Install Dependencies

```bash
# Install Node.js workspace dependencies
npm install

# Install Python backend dependencies
cd apps/backend
uv sync
cd ../..

# Install pre-commit hooks
npm run prepare
```

### 4. Start Development Services

```bash
# Start infrastructure (Redis, MinIO, etc.)
docker compose up -d redis

# Start backend in development mode
npm run dev:backend

# Start frontend in development mode (in another terminal)
npm run dev:frontend
```

### 5. Verify Installation

```bash
# Run type checking
npm run typecheck

# Run linting
npm run lint

# Run tests
npm run test
```

---

## Repository Architecture

ResearchCode Nexus follows a **Turborepo monorepo** structure:

```
researchcode-nexus/
├── apps/
│   ├── frontend/                    # Next.js 15 + shadcn/ui + React Flow
│   │   └── src/
│   │       ├── app/                # Pages (builder, studio, pipelines)
│   │       ├── components/         # UI (ui/, builder/nodes/)
│   │       ├── hooks/             # useWebSocket, useCollaboration
│   │       ├── lib/               # API client, utilities (cn, formatDateTime)
│   │       ├── stores/             # Zustand builder store
│   │       └── types/              # TypeScript types (mirrors backend schemas)
│   └── backend/                     # FastAPI + LangGraph
│       └── src/
│           ├── agents/              # 5 base agents + 7 scientific nodes
│           │   ├── base.py          # BaseAgent + @register_agent decorator
│           │   ├── graph.py         # PipelineOrchestrator (LangGraph state machine)
│           │   ├── prompt_parser.py  # NLP → React Flow graph parser
│           │   ├── hypothesis/      # HypothesisResearcherAgent
│           │   ├── code_gen/        # CodeGeneratorAgent
│           │   ├── simulator/        # PhysicsSimulatorAgent
│           │   ├── analyzer/        # ResultsAnalyzerAgent
│           │   ├── paper_writer/    # PaperWriterAgent
│           │   ├── physics/         # PyTorch, SymPy, LAMMPS nodes
│           │   ├── quantum/         # Qiskit node
│           │   └── bioinformatics/  # RDKit, BioPython nodes
│           ├── api/routers/          # REST endpoints
│           ├── core/                 # Config (40+ env vars), JWT security
│           ├── models/              # SQLModel tables
│           ├── schemas/             # Pydantic request/response models
│           ├── services/            # Sandbox, storage, GitHub, approval
│           ├── templates/            # 5 scientific pipeline starters
│           └── worker/              # Celery tasks
├── packages/
│   ├── shared/                     # Zod schemas, date-fns
│   ├── agents/                    # Shared LangGraph utilities
│   └── ui/                        # shadcn/ui component library
├── docker/                        # Multi-stage Dockerfiles + nginx
├── .github/workflows/              # CI, CD, nightly pipelines
└── docker-compose.yml             # 9-service local development
```

### Package Naming Convention

| Package | Scope | Example |
|---------|-------|---------|
| Frontend app | `@rcn/frontend` | `"@rcn/frontend": "workspace:*"` |
| Backend app | `@rcn/backend` | (Python, uses local path) |
| Shared types | `@rcn/shared` | `"@rcn/shared": "workspace:*"` |
| Agents lib | `@rcn/agents` | `"@rcn/agents": "workspace:*"` |
| UI components | `@rcn/ui` | `"@rcn/ui": "workspace:*"` |

---

## Coding Standards

### TypeScript / React

- **Strict mode** — `strict: true` in `tsconfig.json`
- **No `any`** — Use `unknown` and proper type guards
- **Functional components** — All React components are functional with hooks
- **Naming**:
  - Components: `PascalCase.tsx`
  - Utilities/hooks: `camelCase.ts`
  - Types/schemas: `PascalCase.types.ts`
- **Imports** — Use absolute imports via `@/` alias for src paths

```typescript
// ✅ Good
import { type ResearchPrompt, parsePrompt } from "@/lib/research";
import { Button } from "@/components/ui/button";

// ❌ Bad
import { Button } from "../../../components/ui/button";
```

### Python (Backend)

- **Type hints** — Mandatory for all function signatures
- **Ruff** — Linting and formatting (`ruff check`, `ruff format`)
- **Mypy** — Static type checking (`mypy .`)
- **Async-first** — Use `async def` for all API route handlers
- **Pydantic v2** — All request/response models use Pydantic v2

```python
# ✅ Good
async def run_pipeline(
    prompt: ResearchPrompt,
    session_id: str,
    settings: PipelineSettings,
) -> PipelineResult:
    ...

# ❌ Bad
async def run_pipeline(prompt, session_id, settings):
    ...
```

### Formatting

| Tool | Config | Files |
|------|--------|-------|
| Prettier | `.prettierrc` | TS, JS, JSON, MD, YAML |
| Ruff | `ruff.toml` | Python |
| ESLint | `eslint.config.ts` | TS/TSX |
| MyPy | `mypy.ini` | Python |

```bash
# Format all files
npm run format

# Lint all files
npm run lint

# Type-check all files
npm run typecheck
```

---

## Testing Strategy

### Test Coverage Targets

| Layer | Tool | Target |
|-------|------|--------|
| Frontend | Vitest + Playwright | 80%+ coverage |
| Backend | pytest + pytest-asyncio | 90%+ coverage |
| Shared | Vitest | 95%+ coverage |

### Frontend Testing

```bash
# Unit tests
npm run test -- --filter=@rcn/frontend

# E2E tests
npm run test:e2e -- --filter=@rcn/frontend

# Component tests
npm run test:components -- --filter=@rcn/frontend
```

### Backend Testing

```bash
# Unit tests
cd apps/backend
pytest tests/ -v --cov=src --cov-report=html

# Integration tests
pytest tests/integration/ -v

# Agent-specific tests
pytest tests/agents/ -v -s
```

### Writing Tests

```typescript
// Frontend: Vitest
describe("PipelineBuilder", () => {
  it("should add node to canvas on drag-end", async () => {
    const { getByTestId } = render(<PipelineBuilder />);
    // ...
  });
});
```

```python
# Backend: pytest
class TestResearchPipeline:
    @pytest.mark.asyncio
    async def test_run_hypothesis_agent(self, mock_anthropic):
        result = await run_hypothesis_agent("What causes turbulence?")
        assert result.hypothesis is not None
        assert result.confidence > 0.5
```

---

## Documentation

### Code Documentation

- **TypeScript** — JSDoc for public APIs, inline comments for complex logic
- **Python** — Docstrings (Google style) for all public functions and classes
- **README files** — Every package has a README explaining its purpose

### API Documentation

- FastAPI auto-generates OpenAPI 3.1 spec at `/docs`
- All endpoints must have:
  - Request/response models (Pydantic)
  - HTTP status codes documented
  - Example payloads

```python
@router.post("/pipelines", response_model=PipelineRead)
async def create_pipeline(
    pipeline: PipelineCreate,
    session: AsyncSession = Depends(get_session),
) -> PipelineRead:
    """
    Create a new research pipeline.

    Args:
        pipeline: Pipeline configuration including prompt and settings.
        session: Database session (injected).

    Returns:
        The created pipeline with generated ID and metadata.

    Raises:
        400: If the prompt is invalid or empty.
        422: If the pipeline settings are malformed.
    """
```

---

## Git Workflow

### Branch Naming

| Type | Pattern | Example |
|------|---------|---------|
| Feature | `feat/<short-description>` | `feat/equivariant-transformer` |
| Bugfix | `fix/<issue-description>` | `fix/sandbox-timeout` |
| Docs | `docs/<area>` | `docs/api-authentication` |
| Refactor | `refactor/<area>` | `refactor/agent-state-machine` |

### Commit Messages

We follow **Conventional Commits**:

```
<type>(<scope>): <subject>

[optional body]

[optional footer]
```

| Type | Use for |
|------|---------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `style` | Formatting, no code change |
| `refactor` | Code restructuring |
| `test` | Adding/updating tests |
| `chore` | Maintenance, deps, config |

Examples:

```
feat(agents): add equivariant transformer hypothesis agent
fix(sandbox): resolve timeout rollback race condition
docs(api): add authentication section to OpenAPI docs
test(frontend): add Playwright tests for pipeline builder
```

### Protected Branches

- `main` — Production-ready, requires PR + CI passing
- `develop` — Integration branch, requires PR + CI passing

---

## Pull Request Process

### 1. Before Opening a PR

```bash
# Sync with upstream
git fetch upstream
git checkout develop
git merge upstream/develop

# Create your feature branch
git checkout -b feat/my-feature

# Run full checks
npm run lint
npm run typecheck
npm run test

# Push to your fork
git push origin feat/my-feature
```

### 2. PR Description Template

```markdown
## Summary
<!-- What does this PR do? -->

## Motivation
<!-- Why is this change needed? -->

## Changes
<!-- Detailed list of changes -->

## Testing
<!-- How was this tested? -->

## Checklist
- [ ] Code passes linting and type checking
- [ ] Tests added/updated (90%+ coverage)
- [ ] Documentation updated
- [ ] API breaking changes documented
- [ ] Sandbox execution verified

## Screenshots (if UI change)
<!-- Add screenshots/gifs here -->
```

### 3. Review Requirements

| Requirement | Details |
|------------|---------|
| CI passing | All checks must pass |
| Code coverage | 90%+ for backend, 80%+ for frontend |
| Reviews | 1 approval required for docs/chores, 2 for features |
| No conflicts | Branch must be up-to-date with target |

---

## Reporting Issues

### Bug Reports

Include:
- Platform version (`node -v`, `python --version`)
- Steps to reproduce
- Expected vs actual behavior
- Error logs (full stack traces)
- Environment details (OS, Docker version)

### Feature Requests

Include:
- Problem statement (why is it needed?)
- Proposed solution
- Alternative solutions considered
- Any relevant research/papers

### Security Issues

**DO NOT** open public issues for security vulnerabilities. Email: `security@researchcode-nexus.ai`

---

## Getting Help

| Channel | Use for |
|---------|---------|
| [GitHub Discussions](https://github.com/your-org/researchcode-nexus/discussions) | Questions, ideas |
| [GitHub Issues](https://github.com/your-org/researchcode-nexus/issues) | Bug reports, features |
| Discord (link in README) | Real-time chat |

---

## Acknowledgments

Thank you to all contributors who make ResearchCode Nexus possible!
