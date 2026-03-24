# @rcn/backend

FastAPI backend for ResearchCode Nexus.

## Features

- FastAPI 0.115+ with Pydantic v2 and SQLModel
- LangGraph multi-agent orchestration
- Celery async task queue with Redis
- WebSocket support for real-time updates
- OpenAPI 3.1 auto-generated documentation
- Alembic database migrations

## Development

```bash
cd apps/backend
uv sync --dev
uv run uvicorn app.main:app --reload --port 8000
```

## Architecture

```
src/
├── api/               # FastAPI routers
├── agents/            # LangGraph agent definitions
│   ├── hypothesis/     # Hypothesis researcher agent
│   ├── code_gen/      # Code generator agent
│   ├── simulator/     # Physics simulator agent
│   ├── analyzer/      # Results analyzer agent
│   └── paper_writer/  # LaTeX paper writer agent
├── core/              # Core business logic
│   ├── config.py      # Settings management
│   ├── security.py    # Auth & security
│   └── sandbox/       # Docker sandbox executor
├── models/            # SQLModel database models
│   └── tables/        # Database table definitions
├── services/          # Service layer
│   ├── github/        # GitHub integration
│   ├── storage/       # S3/storage service
│   └── pipeline/     # Pipeline orchestration
├── worker/            # Celery workers
│   └── tasks.py       # Background tasks
├── main.py            # FastAPI app entrypoint
└── schemas/           # Pydantic request/response models
```

## API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json
