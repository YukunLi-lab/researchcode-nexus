"""
ResearchCode Nexus — Artifacts Router
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_auth
from app.models.database import get_session
from app.models.tables import Artifact
from app.schemas.artifact import (
    ArtifactCreate,
    ArtifactUpdate,
    ArtifactRead,
    ArtifactListRead,
    ArtifactDownloadUrl,
)
from app.schemas.common import (
    CreatedResponse,
    UpdatedResponse,
    DeletedResponse,
    PaginatedResponse,
)

router = APIRouter(prefix="/artifacts", tags=["Artifacts"])


@router.get("", response_model=PaginatedResponse[ArtifactRead])
async def list_artifacts(
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    artifact_type: str | None = Query(default=None, alias="type"),
    run_id: str | None = Query(default=None),
    name: str | None = Query(default=None),
) -> PaginatedResponse[ArtifactRead]:
    """List all artifacts accessible to the user."""
    base_query = select(Artifact)
    count_query = select(func.count(Artifact.id))

    if artifact_type:
        base_query = base_query.where(Artifact.artifact_type == artifact_type)
        count_query = count_query.where(Artifact.artifact_type == artifact_type)
    if run_id:
        base_query = base_query.where(Artifact.run_id == run_id)
        count_query = count_query.where(Artifact.run_id == run_id)
    if name:
        name_pattern = f"%{name}%"
        base_query = base_query.where(Artifact.name.ilike(name_pattern))
        count_query = count_query.where(Artifact.name.ilike(name_pattern))

    total = (await session.execute(count_query)).scalar_one_or_none() or 0
    offset = (page - 1) * page_size
    query = base_query.order_by(Artifact.created_at.desc()).offset(offset).limit(page_size)
    result = await session.execute(query)
    artifacts = result.scalars().all()

    return PaginatedResponse.create(
        items=[ArtifactRead.model_validate(a) for a in artifacts],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=CreatedResponse[ArtifactRead], status_code=status.HTTP_201_CREATED)
async def create_artifact(
    data: ArtifactCreate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> CreatedResponse[ArtifactRead]:
    """Register a new artifact (usually created by a pipeline run)."""
    artifact = Artifact(
        name=data.name,
        description=data.description,
        artifact_type=data.artifact_type,
        tags=data.tags or [],
        metadata=data.metadata or {},
        run_id=data.run_id,
        version="v0.0.1",
    )
    session.add(artifact)
    await session.commit()
    await session.refresh(artifact)
    return CreatedResponse(
        item=ArtifactRead.model_validate(artifact),
        message="Artifact registered",
    )


@router.get("/{artifact_id}", response_model=ArtifactRead)
async def get_artifact(
    artifact_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> ArtifactRead:
    """Get artifact details by ID."""
    result = await session.execute(select(Artifact).where(Artifact.id == artifact_id))
    artifact = result.scalar_one_or_none()
    if artifact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact {artifact_id} not found",
        )
    return ArtifactRead.model_validate(artifact)


@router.patch("/{artifact_id}", response_model=UpdatedResponse[ArtifactRead])
async def update_artifact(
    artifact_id: str,
    data: ArtifactUpdate,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> UpdatedResponse[ArtifactRead]:
    """Update artifact metadata, tags, or description."""
    result = await session.execute(select(Artifact).where(Artifact.id == artifact_id))
    artifact = result.scalar_one_or_none()
    if artifact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact {artifact_id} not found",
        )
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(artifact, key, value)
    await session.commit()
    await session.refresh(artifact)
    return UpdatedResponse(
        item=ArtifactRead.model_validate(artifact),
        message="Artifact updated",
    )


@router.delete("/{artifact_id}", response_model=DeletedResponse)
async def delete_artifact(
    artifact_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> DeletedResponse:
    """Delete an artifact and its associated storage file."""
    result = await session.execute(select(Artifact).where(Artifact.id == artifact_id))
    artifact = result.scalar_one_or_none()
    if artifact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact {artifact_id} not found",
        )
    # TODO: Delete from S3/DVC storage
    await session.delete(artifact)
    await session.commit()
    return DeletedResponse(message="Artifact deleted")


@router.get("/{artifact_id}/download", response_model=ArtifactDownloadUrl)
async def get_artifact_download_url(
    artifact_id: str,
    session: AsyncSession = Depends(get_session),
    user_id: str = Depends(require_auth),
) -> ArtifactDownloadUrl:
    """Get a pre-signed URL to download the artifact."""
    result = await session.execute(select(Artifact).where(Artifact.id == artifact_id))
    artifact = result.scalar_one_or_none()
    if artifact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Artifact {artifact_id} not found",
        )
    # TODO: Generate pre-signed S3 URL
    return ArtifactDownloadUrl(
        artifact_id=artifact_id,
        download_url=artifact.storage_url or f"/api/v1/artifacts/{artifact_id}/file",
        expires_in_seconds=3600,
    )
