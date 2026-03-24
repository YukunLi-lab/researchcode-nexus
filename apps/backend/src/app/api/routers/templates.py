"""
Pipeline Template Router

API endpoints for scientific pipeline templates.
"""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.routers.dependencies import get_session, get_current_user
from app.models.tables import PipelineTemplate
from app.schemas.template import (
    PipelineTemplateCreate,
    PipelineTemplateRead,
    PipelineTemplateUpdate,
    PipelineTemplateListRead,
    TemplateCategoryRead,
)

router = APIRouter(prefix="/templates", tags=["templates"])


@router.get("", response_model=PipelineTemplateListRead)
async def list_templates(
    session: Annotated[AsyncSession, Depends(get_session)],
    category: str | None = Query(None, description="Filter by category"),
    domain: str | None = Query(None, description="Filter by domain"),
    difficulty: str | None = Query(None, description="Filter by difficulty"),
    search: str | None = Query(None, description="Search in name/description"),
    featured: bool | None = Query(None, description="Only featured templates"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=50),
) -> PipelineTemplateListRead:
    """
    List pipeline templates with optional filtering.

    Categories:
    - physics_ml: Physics + Machine Learning
    - quantum: Quantum computing
    - bioinformatics: Computational biology
    - materials: Materials science
    - general_ml: General ML pipelines
    """
    query = select(PipelineTemplate)

    if category:
        query = query.where(PipelineTemplate.category == category)
    if domain:
        query = query.where(PipelineTemplate.domain == domain)
    if difficulty:
        query = query.where(PipelineTemplate.difficulty == difficulty)
    if featured:
        query = query.where(PipelineTemplate.is_featured == True)
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            (PipelineTemplate.name.ilike(search_pattern)) |
            (PipelineTemplate.description.ilike(search_pattern))
        )

    # Count total
    count_query = select(func.count(PipelineTemplate.id)).where(query.whereclause)
    total_result = await session.execute(count_query)
    total = total_result.scalar() or 0

    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size).order_by(PipelineTemplate.use_count.desc())

    result = await session.execute(query)
    templates = result.scalars().all()

    return PipelineTemplateListRead(
        items=[PipelineTemplateRead.model_validate(t) for t in templates],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/categories", response_model=list[TemplateCategoryRead])
async def list_categories(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> list[TemplateCategoryRead]:
    """List all template categories with counts."""
    categories = [
        {
            "category": "physics_ml",
            "name": "Physics ML",
            "description": "Machine learning for physics simulations, PyTorch models, and scientific computing",
            "examples": ["Neural network potential fitting", "Molecular dynamics with ML force fields", "Quantum Monte Carlo"],
        },
        {
            "category": "quantum",
            "name": "Quantum Computing",
            "description": "Quantum circuit execution, VQC, QAOA, and hybrid quantum-classical algorithms",
            "examples": ["Variational Quantum Eigensolver", "Quantum Machine Learning", "Bell state experiments"],
        },
        {
            "category": "bioinformatics",
            "name": "Bioinformatics",
            "description": "Sequence analysis, molecular dynamics, and computational biology pipelines",
            "examples": ["DNA sequence alignment", "Protein structure prediction", "RDKit molecular property prediction"],
        },
        {
            "category": "materials",
            "name": "Materials Science",
            "description": "Materials modeling, LAMMPS simulations, and DFT calculations",
            "examples": ["Crystal structure prediction", "Phase diagram construction", "Mechanical property prediction"],
        },
        {
            "category": "general_ml",
            "name": "General ML",
            "description": "General-purpose machine learning pipelines for scientific applications",
            "examples": ["Tabular data classification", "Time series forecasting", "Image classification"],
        },
    ]

    # Get counts per category
    result = await session.execute(
        select(PipelineTemplate.category, func.count(PipelineTemplate.id))
        .group_by(PipelineTemplate.category)
    )
    counts = dict(result.all())

    return [
        TemplateCategoryRead(
            category=c["category"],
            name=c["name"],
            description=c["description"],
            template_count=counts.get(c["category"], 0),
            examples=c["examples"],
        )
        for c in categories
    ]


@router.get("/{slug}", response_model=PipelineTemplateRead)
async def get_template(
    slug: str,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> PipelineTemplateRead:
    """Get a template by slug."""
    result = await session.execute(
        select(PipelineTemplate).where(PipelineTemplate.slug == slug)
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template '{slug}' not found",
        )

    # Increment use count
    template.use_count += 1
    await session.commit()

    return PipelineTemplateRead.model_validate(template)


@router.post("", response_model=PipelineTemplateRead, status_code=status.HTTP_201_CREATED)
async def create_template(
    data: PipelineTemplateCreate,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[Any, Depends(get_current_user)],
) -> PipelineTemplateRead:
    """Create a new pipeline template (admin/researcher only)."""
    # Check if slug exists
    existing = await session.execute(
        select(PipelineTemplate).where(PipelineTemplate.slug == data.slug)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Template with slug '{data.slug}' already exists",
        )

    template = PipelineTemplate(**data.model_dump())
    session.add(template)
    await session.commit()
    await session.refresh(template)

    return PipelineTemplateRead.model_validate(template)


@router.patch("/{slug}", response_model=PipelineTemplateRead)
async def update_template(
    slug: str,
    data: PipelineTemplateUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
    user: Annotated[Any, Depends(get_current_user)],
) -> PipelineTemplateRead:
    """Update a template (admin only)."""
    result = await session.execute(
        select(PipelineTemplate).where(PipelineTemplate.slug == slug)
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Template '{slug}' not found",
        )

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(template, key, value)

    await session.commit()
    await session.refresh(template)

    return PipelineTemplateRead.model_validate(template)
