# ResearchCode Nexus — Project Guide

This is a Turborepo monorepo for a **FAIR-compliant AI-native research platform**.

## Tech Stack

- **Frontend**: Next.js 15 (App Router), React 19, TypeScript 5.7, Tailwind CSS 4, React Flow 12, Zustand, TanStack Query v5, shadcn/ui
- **Backend**: FastAPI 0.115, Pydantic v2, SQLModel + Alembic, LangGraph, Celery + Redis, WebSockets
- **Scientific**: PyTorch, SymPy, Qiskit, RDKit, LAMMPS (via ASE), BioPython
- **DevOps**: Docker + docker-compose, Turborepo 2.x, GitHub Actions

## Key Directory Structure

```
apps/frontend/src/      # Next.js pages and components
apps/backend/src/        # FastAPI application
packages/               # Shared UI components, types, schemas
docker/                 # Multi-stage Dockerfiles
.github/workflows/      # CI/CD pipelines
```

## Development Commands

```bash
# Install all dependencies
npm install

# Start backend (FastAPI on :8000)
cd apps/backend && uv sync && uv run uvicorn app.main:app --reload

# Start frontend (Next.js on :3000)
npm run dev:frontend

# Run linting/formatting
npm run lint
npm run format

# Run type checking
npm run typecheck

# Run tests
npm run test --workspace=apps/frontend
cd apps/backend && uv run pytest tests/ -v
```

## Environment Variables

Copy `.env.example` to `.env` and configure at minimum:
- `ANTHROPIC_API_KEY` — Required for AI agent features
- `DATABASE_URL` — SQLite for dev, PostgreSQL for production
- `REDIS_URL` — Redis connection string

## API

- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Frontend: `http://localhost:3000`

## Testing Approach

- **Frontend**: Vitest + React Testing Library + Playwright (E2E)
- **Backend**: pytest + pytest-asyncio (unit + integration)
- **Coverage targets**: 90% backend, 80% frontend

## Code Style

- **Python**: Ruff (lint/format) + MyPy (type check)
- **TypeScript**: ESLint + Prettier
- **Commits**: Conventional Commits (`feat()`, `fix()`, `docs()`, etc.)
- **Branch naming**: `feat/<description>`, `fix/<issue>`, `docs/<area>`

## Key Patterns

### Registering a New Agent Type

1. Create `app/agents/<type>/__init__.py` with a class inheriting from `BaseAgent`
2. Decorate with `@register_agent("my_type")`
3. Add icon and label in `frontend/src/components/builder/nodes/`
4. Add template to `app/templates/starter_physics_ml.py`

### Adding a New API Endpoint

1. Add Pydantic schema to `app/schemas/<resource>.py`
2. Add route to `app/api/routers/<resource>.py`
3. Register router in `app/main.py`
4. Add TypeScript type to `frontend/src/types/api.ts`
5. Add API method to `frontend/src/lib/api.ts`

## Docker

```bash
# Development
docker compose up -d

# Production build
docker build -f docker/Dockerfile.backend -t rcn-backend .
docker build -f docker/Dockerfile.frontend -t rcn-frontend .

# Production compose
docker compose -f docker-compose.yml -f docker/compose.prod.yml up -d
```
