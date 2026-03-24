"""
Pipeline Template Schemas

Pydantic schemas for scientific pipeline templates.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class PipelineTemplateBase(BaseModel):
    """Base template schema."""

    slug: str = Field(..., min_length=1, max_length=100, pattern=r"^[a-z0-9-]+$")
    name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    category: str = Field(..., pattern=r"^(physics_ml|quantum|bioinformatics|materials|general_ml)$")
    domain: str = Field(..., min_length=1)
    scientific_fields: list[str] = Field(default_factory=list)
    difficulty: str = Field(default="intermediate", pattern=r"^(beginner|intermediate|advanced)$")
    tags: list[str] = Field(default_factory=list)
    required_packages: list[str] = Field(default_factory=list)


class PipelineTemplateCreate(PipelineTemplateBase):
    """Schema for creating a template."""

    graph_definition: dict[str, Any] = Field(default_factory=dict)
    version: str = Field(default="1.0.0")
    author: str = Field(default="ResearchCode Team")
    source_url: str | None = None
    example_input: dict[str, Any] | None = None
    expected_output_description: str | None = None


class PipelineTemplateUpdate(BaseModel):
    """Schema for updating a template."""

    name: str | None = None
    description: str | None = None
    graph_definition: dict[str, Any] | None = None
    is_featured: bool | None = None
    is_verified: bool | None = None
    tags: list[str] | None = None
    required_packages: list[str] | None = None


class PipelineTemplateRead(PipelineTemplateBase):
    """Schema for reading a template."""

    id: str
    slug: str
    name: str
    description: str
    category: str
    domain: str
    scientific_fields: list[str]
    difficulty: str
    version: str
    min_api_version: str
    author: str
    source_url: str | None
    tags: list[str]
    required_packages: list[str]
    graph_definition: dict[str, Any]
    use_count: int
    is_featured: bool
    is_verified: bool
    example_input: dict[str, Any] | None
    expected_output_description: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PipelineTemplateListRead(BaseModel):
    """Paginated template list."""

    items: list[PipelineTemplateRead]
    total: int
    page: int
    page_size: int
    pages: int


class TemplateCategoryRead(BaseModel):
    """Template category with counts."""

    category: str
    name: str
    description: str
    template_count: int
    examples: list[str]
