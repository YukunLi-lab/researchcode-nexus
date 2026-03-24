"""
ResearchCode Nexus — Pipelines Router

REST endpoints for pipeline CRUD operations and execution.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_auth
from app.models.database import get_session
from app.models.tables import Pipeline, PipelineRun, AgentNode
from app.schemas.pipeline import (
    PipelineCreate,
    PipelineUpdate,
    PipelineRead,
    PipelineDetailRead,
    PipelineListRead,
    PipelineRunCreate,
    PipelineRunRead,
    PipelineRunSummary,
    AgentNodeCreate,
    AgentNodeUpdate,
    AgentNodeRead,
)
from app.schemas.common import (
    CreatedResponse,
    UpdatedResponse,
    DeletedResponse,
    PaginatedResponse,
)

router = APIRouter(prefix="/pipelines", tags=["Pipelines"])


# =============================================================================
# Pipeline CRUD
# =============================================================================


@router.get("", response_model=PaginatedResponse[PipelineRead])
async def list_pipelines(
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None, description="Search by name/description"),
) -> PaginatedResponse[PipelineRead]:
    """
    List all pipelines accessible to the current user.

    Supports pagination, status filtering, and text search.
    """
    # Build query
    base_query = select(Pipeline)
    count_query = select(func.count(Pipeline.id))

    if status_filter:
        base_query = base_query.where(Pipeline.status == status_filter)
        count_query = count_query.where(Pipeline.status == status_filter)

    if search:
        search_pattern = f"%{search}%"
        base_query = base_query.where(
            Pipeline.name.ilike(search_pattern) | Pipeline.description.ilike(search_pattern)
        )
        count_query = count_query.where(
            Pipeline.name.ilike(search_pattern) | Pipeline.description.ilike(search_pattern)
        )

    # Get total count
    total = (await session.execute(count_query)).scalar_one_or_none() or 0

    # Get paginated results
    offset = (page - 1) * page_size
    query = base_query.order_by(Pipeline.updated_at.desc()).offset(offset).limit(page_size)
    result = await session.execute(query)
    pipelines = result.scalars().all()

    return PaginatedResponse.create(
        items=[PipelineRead.model_validate(p) for p in pipelines],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=CreatedResponse[PipelineRead], status_code=status.HTTP_201_CREATED)
async def create_pipeline(
    data: PipelineCreate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> CreatedResponse[PipelineRead]:
    """
    Create a new research pipeline.

    Optionally base it on a template by providing `template_id`.
    """
    pipeline = Pipeline(
        name=data.name,
        description=data.description,
        settings=data.settings or {},
        graph_definition=data.graph_definition or {},
        owner_id=user_id,
        template_id=data.template_id,
        status="draft",
    )
    session.add(pipeline)
    await session.commit()
    await session.refresh(pipeline)

    return CreatedResponse(
        item=PipelineRead.model_validate(pipeline),
        message="Pipeline created successfully",
    )


@router.get("/{pipeline_id}", response_model=PipelineDetailRead)
async def get_pipeline(
    pipeline_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> PipelineDetailRead:
    """Get a pipeline by ID with full node and run details."""
    result = await session.execute(select(Pipeline).where(Pipeline.id == pipeline_id))
    pipeline = result.scalar_one_or_none()

    if pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline {pipeline_id} not found",
        )

    # Load nodes
    nodes_result = await session.execute(
        select(AgentNode).where(AgentNode.pipeline_id == pipeline_id)
    )
    nodes = nodes_result.scalars().all()

    # Load recent runs (last 10)
    runs_result = await session.execute(
        select(PipelineRun)
        .where(PipelineRun.pipeline_id == pipeline_id)
        .order_by(PipelineRun.started_at.desc())
        .limit(10)
    )
    runs = runs_result.scalars().all()

    return PipelineDetailRead(
        **PipelineRead.model_validate(pipeline).model_dump(),
        nodes=[AgentNodeRead.model_validate(n) for n in nodes],
        runs=[PipelineRunSummary.model_validate(r) for r in runs],
    )


@router.patch("/{pipeline_id}", response_model=UpdatedResponse[PipelineRead])
async def update_pipeline(
    pipeline_id: str,
    data: PipelineUpdate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> UpdatedResponse[PipelineRead]:
    """Update a pipeline's name, description, graph, or status."""
    result = await session.execute(select(Pipeline).where(Pipeline.id == pipeline_id))
    pipeline = result.scalar_one_or_none()

    if pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline {pipeline_id} not found",
        )

    # Update only provided fields
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(pipeline, key, value)

    await session.commit()
    await session.refresh(pipeline)

    return UpdatedResponse(
        item=PipelineRead.model_validate(pipeline),
        message="Pipeline updated successfully",
    )


@router.delete("/{pipeline_id}", response_model=DeletedResponse)
async def delete_pipeline(
    pipeline_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> DeletedResponse:
    """Delete a pipeline and all its associated runs and nodes."""
    result = await session.execute(select(Pipeline).where(Pipeline.id == pipeline_id))
    pipeline = result.scalar_one_or_none()

    if pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline {pipeline_id} not found",
        )

    await session.delete(pipeline)
    await session.commit()

    return DeletedResponse(message="Pipeline deleted successfully")


# =============================================================================
# Pipeline Run
# =============================================================================


@router.post("/{pipeline_id}/runs", response_model=CreatedResponse[PipelineRunRead], status_code=status.HTTP_201_CREATED)
async def create_pipeline_run(
    pipeline_id: str,
    data: PipelineRunCreate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> CreatedResponse[PipelineRunRead]:
    """
    Start a new execution run of a pipeline.

    The run is queued as a Celery background task and executed
    asynchronously by the agent orchestration graph.
    """
    # Verify pipeline exists
    pipeline_result = await session.execute(
        select(Pipeline).where(Pipeline.id == pipeline_id)
    )
    pipeline = pipeline_result.scalar_one_or_none()
    if pipeline is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline {pipeline_id} not found",
        )

    from datetime import datetime, timezone

    run = PipelineRun(
        pipeline_id=pipeline_id,
        status="pending",
        triggered_by=user_id,
        prompt_snapshot=data.prompt,
        result_summary={},
        started_at=datetime.now(timezone.utc),
    )
    session.add(run)
    await session.commit()
    await session.refresh(run)

    # Enqueue Celery task
    from app.worker.tasks import run_pipeline_task
    run_pipeline_task.delay(str(run.id), data.prompt, data.settings or {})

    return CreatedResponse(
        item=PipelineRunRead.model_validate(run),
        message="Pipeline run started",
    )


@router.get("/{pipeline_id}/runs", response_model=PaginatedResponse[PipelineRunSummary])
async def list_pipeline_runs(
    pipeline_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> PaginatedResponse[PipelineRunSummary]:
    """List all runs for a specific pipeline."""
    base_query = select(PipelineRun).where(PipelineRun.pipeline_id == pipeline_id)
    count_query = select(func.count(PipelineRun.id)).where(PipelineRun.pipeline_id == pipeline_id)

    total = (await session.execute(count_query)).scalar_one_or_none() or 0
    offset = (page - 1) * page_size
    query = base_query.order_by(PipelineRun.started_at.desc()).offset(offset).limit(page_size)
    result = await session.execute(query)
    runs = result.scalars().all()

    return PaginatedResponse.create(
        items=[PipelineRunSummary.model_validate(r) for r in runs],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{pipeline_id}/runs/{run_id}", response_model=PipelineRunRead)
async def get_pipeline_run(
    pipeline_id: str,
    run_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> PipelineRunRead:
    """Get details of a specific pipeline run."""
    result = await session.execute(
        select(PipelineRun).where(
            PipelineRun.id == run_id,
            PipelineRun.pipeline_id == pipeline_id,
        )
    )
    run = result.scalar_one_or_none()
    if run is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pipeline run {run_id} not found",
        )
    return PipelineRunRead.model_validate(run)


# =============================================================================
# Agent Nodes
# =============================================================================


@router.post("/{pipeline_id}/nodes", response_model=CreatedResponse[AgentNodeRead], status_code=status.HTTP_201_CREATED)
async def create_node(
    pipeline_id: str,
    data: AgentNodeCreate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> CreatedResponse[AgentNodeRead]:
    """Add a new agent node to a pipeline."""
    node = AgentNode(
        pipeline_id=pipeline_id,
        node_type=data.node_type,
        label=data.label,
        position_x=data.position_x,
        position_y=data.position_y,
        config=data.config or {},
        input_ports=data.input_ports or [],
        output_ports=data.output_ports or [],
        condition=data.condition,
        status="pending",
    )
    session.add(node)
    await session.commit()
    await session.refresh(node)
    return CreatedResponse(
        item=AgentNodeRead.model_validate(node),
        message="Node added to pipeline",
    )


@router.patch("/{pipeline_id}/nodes/{node_id}", response_model=UpdatedResponse[AgentNodeRead])
async def update_node(
    pipeline_id: str,
    node_id: str,
    data: AgentNodeUpdate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> UpdatedResponse[AgentNodeRead]:
    """Update an agent node's configuration or position."""
    result = await session.execute(
        select(AgentNode).where(
            AgentNode.id == node_id,
            AgentNode.pipeline_id == pipeline_id,
        )
    )
    node = result.scalar_one_or_none()
    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node {node_id} not found",
        )

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(node, key, value)

    await session.commit()
    await session.refresh(node)
    return UpdatedResponse(
        item=AgentNodeRead.model_validate(node),
        message="Node updated",
    )


@router.delete("/{pipeline_id}/nodes/{node_id}", response_model=DeletedResponse)
async def delete_node(
    pipeline_id: str,
    node_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> DeletedResponse:
    """Remove a node from a pipeline."""
    result = await session.execute(
        select(AgentNode).where(
            AgentNode.id == node_id,
            AgentNode.pipeline_id == pipeline_id,
        )
    )
    node = result.scalar_one_or_none()
    if node is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Node {node_id} not found",
        )
    await session.delete(node)
    await session.commit()
    return DeletedResponse(message="Node removed from pipeline")
