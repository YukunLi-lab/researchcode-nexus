"""
ResearchCode Nexus — Celery Tasks

Background tasks for:
- Pipeline execution (orchestrated by LangGraph)
- Artifact storage uploads
- DVC tracking operations
- GitHub push operations
- Notification delivery
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any

from celery import Celery
from celery.signals import worker_shutdown, worker_init
from sqlalchemy import select, update

from app.core.config import settings

# =============================================================================
# Celery App
# =============================================================================

celery_app = Celery(
    "researchcode_nexus",
    broker=settings.celery_broker_url or settings.redis_url,
    backend=settings.celery_result_backend or settings.redis_url,
    include=["app.worker.tasks"],
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=settings.sandbox_timeout_seconds + 60,
    task_soft_time_limit=settings.sandbox_timeout_seconds,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
    result_expires=3600 * 24,  # 24 hours
    task_routes={
        "app.worker.tasks.run_pipeline_task": {"queue": "pipeline"},
        "app.worker.tasks.upload_artifact_task": {"queue": "storage"},
        "app.worker.tasks.push_to_github_task": {"queue": "github"},
        "app.worker.tasks.track_dvc_task": {"queue": "storage"},
        "app.worker.tasks.send_notification_task": {"queue": "notifications"},
    },
)


# =============================================================================
# Signal Handlers
# =============================================================================

@worker_init.connect
def on_worker_init(**kwargs: Any) -> None:
    """Initialize resources on worker startup."""
    from app.models.database import engine
    from app.models.tables import SQLModel  # noqa: F401
    print("[Celery] Worker initialized")


@worker_shutdown.connect
def on_worker_shutdown(**kwargs: Any) -> None:
    """Cleanup resources on worker shutdown."""
    print("[Celery] Worker shutting down")


# =============================================================================
# Pipeline Execution Task
# =============================================================================


@celery_app.task(bind=True, name="app.worker.tasks.run_pipeline_task")
def run_pipeline_task(
    self,
    run_id: str,
    prompt: str,
    settings_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Execute a pipeline run asynchronously via the orchestrator graph.

    This is the main entry point for pipeline execution.
    Runs in a Celery worker with full pipeline orchestration.
    """
    from app.agents.graph import PipelineOrchestrator
    from app.models.database import session_factory
    from app.models.tables import PipelineRun, PipelineRunNode, ProvenanceLog

    async def _execute() -> dict[str, Any]:
        # Load run from DB
        async with session_factory() as session:
            result = await session.execute(
                select(PipelineRun).where(PipelineRun.id == run_id)
            )
            run = result.scalar_one_or_none()
            if run is None:
                return {"success": False, "error": f"Run {run_id} not found"}

            pipeline_id = run.pipeline_id

            # Update run status to running
            await session.execute(
                update(PipelineRun)
                .where(PipelineRun.id == run_id)
                .values(status="running", started_at=datetime.now(timezone.utc))
            )
            await session.commit()

        # Execute pipeline
        orchestrator = PipelineOrchestrator()
        result = await orchestrator.execute(
            run_id=run_id,
            pipeline_id=pipeline_id,
            prompt=prompt,
            config=settings_overrides or {},
        )

        # Update run with results
        async with session_factory() as session:
            update_values: dict[str, Any] = {
                "status": "completed" if result["success"] else "failed",
                "completed_at": datetime.now(timezone.utc),
                "result_summary": result.get("results", {}),
                "metrics": {
                    "duration_seconds": result.get("duration_seconds", 0),
                    "total_tokens": result.get("total_tokens", 0),
                    "error": result.get("error"),
                },
            }

            if not result["success"]:
                update_values["error_message"] = result.get("error", "Unknown error")

            await session.execute(
                update(PipelineRun)
                .where(PipelineRun.id == run_id)
                .values(**update_values)
            )

            # Store provenance records
            for prov in result.get("provenance", []):
                session.add(ProvenanceLog(**prov))
            await session.commit()

        return result

    # Run async code in worker
    return asyncio.run(_execute())


# =============================================================================
# Artifact Tasks
# =============================================================================


@celery_app.task(bind=True, name="app.worker.tasks.upload_artifact_task")
def upload_artifact_task(
    self,
    artifact_id: str,
    file_path: str,
) -> dict[str, Any]:
    """Upload an artifact to S3/DVC storage."""
    from app.services.storage import StorageService

    async def _upload() -> dict[str, Any]:
        storage = StorageService()
        url = await storage.upload_file(artifact_id, file_path)
        return {"success": True, "url": url}

    return asyncio.run(_upload())


@celery_app.task(bind=True, name="app.worker.tasks.track_dvc_task")
def track_dvc_task(
    self,
    run_id: str,
    artifact_paths: list[str],
) -> dict[str, Any]:
    """Track artifacts with DVC for versioning."""
    # DVC tracking is a synchronous process
    import subprocess

    try:
        for path in artifact_paths:
            subprocess.run(
                ["dvc", "add", path],
                check=True,
                capture_output=True,
            )
        # Push to remote
        subprocess.run(
            ["dvc", "push"],
            check=True,
            capture_output=True,
        )
        return {"success": True, "tracked": artifact_paths}
    except subprocess.CalledProcessError as e:
        return {"success": False, "error": e.stderr.decode()}


# =============================================================================
# GitHub Tasks
# =============================================================================


@celery_app.task(bind=True, name="app.worker.tasks.push_to_github_task")
def push_to_github_task(
    self,
    run_id: str,
    repo_url: str,
    branch: str = "main",
) -> dict[str, Any]:
    """Push generated code/results to GitHub."""
    from app.services.github import GitHubService

    async def _push() -> dict[str, Any]:
        github = GitHubService()
        result = await github.push_pipeline_results(run_id, repo_url, branch)
        return result

    return asyncio.run(_push())


# =============================================================================
# Notification Tasks
# =============================================================================


@celery_app.task(bind=True, name="app.worker.tasks.send_notification_task")
def send_notification_task(
    self,
    user_id: str,
    notification_type: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """Send a notification to a user (email, webhook, etc.)."""
    # Placeholder for notification system
    return {
        "success": True,
        "sent_to": user_id,
        "type": notification_type,
    }


# =============================================================================
# Scheduled Tasks
# =============================================================================

@celery_app.on_after_finalize.connect
def setup_periodic_tasks(sender: Celery, **kwargs: Any) -> None:
    """Set up periodic/beat tasks."""
    # Example: Clean up expired sessions every hour
    # sender.add_periodic_task(3600, cleanup_expired_sessions.s())


# =============================================================================
# Task Signatures (for chaining/callbacks)
# =============================================================================

PipelineChain = run_pipeline_task.signature
ArtifactUploadChain = upload_artifact_task.signature | track_dvc_task.signature
GitHubPushChain = (
    run_pipeline_task.signature
    | upload_artifact_task.signature
    | push_to_github_task.signature
)


__all__ = [
    "celery_app",
    "run_pipeline_task",
    "upload_artifact_task",
    "track_dvc_task",
    "push_to_github_task",
    "send_notification_task",
]
