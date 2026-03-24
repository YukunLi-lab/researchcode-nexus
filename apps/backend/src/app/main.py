"""
ResearchCode Nexus — FastAPI Application Entry Point

REST API + WebSockets for the ResearchCode Nexus platform.
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import (
    FastAPI,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.trace import Status, StatusCode

from app.core.config import settings
from app.models.database import create_db_and_tables
from app.api.routers import pipelines, artifacts, agents, collaboration, templates

# =============================================================================
# Lifespan
# =============================================================================

_start_time = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: startup and shutdown."""
    # Startup
    await create_db_and_tables()

    # Seed scientific pipeline templates
    from app.models.database import async_session
    from app.templates import seed_templates
    async with async_session() as session:
        await seed_templates(session)

    print(f"[ResearchCode Nexus] Backend started — {settings.app_version}")

    # Initialize OpenTelemetry
    if settings.otel_exporter_otlp_endpoint:
        resource = Resource.create({"service.name": settings.otel_service_name})
        provider = TracerProvider(resource=resource)
        exporter = OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint)
        provider.add_span_processor(BatchSpanProcessor(exporter))
        trace.set_tracer_provider(provider)

    yield

    # Shutdown
    print("[ResearchCode Nexus] Backend shutting down...")


# =============================================================================
# FastAPI App
# =============================================================================

app = FastAPI(
    title="ResearchCode Nexus API",
    description=(
        "FAIR-compliant AI-native platform for generating, executing, "
        "validating, and publishing full-stack scientific research pipelines. "
        "Powered by LangGraph agents, FastAPI, and PyTorch/Qiskit."
    ),
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ============================================================================
# Middleware
# ============================================================================

# GZip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next: Any) -> Response:
    start = time.time()
    response = await call_next(request)
    process_time = time.time() - start
    response.headers["X-Process-Time"] = str(round(process_time, 4))
    response.headers["X-App-Version"] = settings.app_version
    return response


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch all unhandled exceptions."""
    trace.get_current_span().set_status(Status(StatusCode.ERROR, str(exc)))

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An internal error occurred",
                "detail": str(exc) if settings.debug else None,
            },
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        },
    )


# ============================================================================
# Health Checks
# ============================================================================


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, Any]:
    """Basic health check."""
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.environment,
        "uptime_seconds": round(time.time() - _start_time, 2),
    }


@app.get("/health/detailed", tags=["Health"])
async def detailed_health_check() -> dict[str, Any]:
    """Detailed health check with component status."""
    from app.models.database import engine

    db_healthy = True
    redis_healthy = True
    sandbox_healthy = settings.sandbox_enabled

    try:
        # Check database
        import sqlite3
        if settings.database_url.startswith("sqlite"):
            # Direct SQLite check
            db_path = settings.database_url.split("///")[-1]
            sqlite3.connect(db_path).close()
    except Exception:
        db_healthy = False

    try:
        # Check Redis
        import redis
        r = redis.from_url(settings.redis_url)
        r.ping()
    except Exception:
        redis_healthy = False

    overall = "healthy" if (db_healthy and redis_healthy) else "degraded"

    return {
        "status": overall,
        "version": settings.app_version,
        "environment": settings.environment,
        "uptime_seconds": round(time.time() - _start_time, 2),
        "components": {
            "database": {
                "status": "healthy" if db_healthy else "unhealthy",
                "url": settings.database_url.split("@")[-1] if "@" in settings.database_url else "sqlite",
            },
            "redis": {
                "status": "healthy" if redis_healthy else "unhealthy",
            },
            "sandbox": {
                "status": "enabled" if sandbox_healthy else "disabled",
            },
        },
    }


@app.get("/readiness", tags=["Health"])
async def readiness_check() -> dict[str, str]:
    """Kubernetes readiness probe."""
    return {"status": "ready"}


@app.get("/livez", tags=["Health"])
async def liveness_check() -> dict[str, str]:
    """Kubernetes liveness probe."""
    return {"status": "alive"}


# ============================================================================
# API Routers
# ============================================================================

# Pipelines: CRUD + runs
app.include_router(
    pipelines.router,
    prefix=settings.api_prefix,
)

# Artifacts: CRUD + download
app.include_router(
    artifacts.router,
    prefix=settings.api_prefix,
)

# Agents: execution, prompt parsing, WebSocket streaming, approvals
app.include_router(
    agents.router,
    prefix=settings.api_prefix,
)

# Collaboration: WebSocket for real-time collaborative editing
app.include_router(
    collaboration.router,
    prefix=settings.api_prefix,
)

# Scientific pipeline templates
app.include_router(
    templates.router,
    prefix=settings.api_prefix,
)


# ============================================================================
# Root
# ============================================================================


@app.get("/", tags=["Root"])
async def root() -> dict[str, Any]:
    """Root endpoint with API information."""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "ResearchCode Nexus — FAIR-compliant AI-native research platform",
        "docs": "/docs",
        "openapi": "/openapi.json",
        "health": "/health",
    }


# ============================================================================
# OpenTelemetry Instrumentation
# ============================================================================

if settings.otel_exporter_otlp_endpoint:
    FastAPIInstrumentor.instrument_app(app)


__all__ = ["app"]
