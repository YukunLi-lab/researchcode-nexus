"""
Scientific Pipeline Template Seeds

Seeds the database with 5 domain-specific pipeline templates.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tables import PipelineTemplate
from app.templates.starter_physics_ml import TEMPLATES

logger = logging.getLogger(__name__)


async def seed_templates(session: AsyncSession) -> dict[str, int]:
    """
    Seed all scientific pipeline templates into the database.

    Returns:
        Dict with 'created' and 'updated' counts
    """
    created = 0
    updated = 0

    for template_data in TEMPLATES:
        # Check if template already exists
        from sqlalchemy import select

        result = await session.execute(
            select(PipelineTemplate).where(PipelineTemplate.slug == template_data["slug"])
        )
        existing = result.scalar_one_or_none()

        if existing:
            # Update existing
            for key, value in template_data.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)
            updated += 1
        else:
            # Create new
            template = PipelineTemplate(**template_data)
            session.add(template)
            created += 1

    await session.commit()
    logger.info(f"Template seeding complete: {created} created, {updated} updated")

    return {"created": created, "updated": updated}


async def verify_templates(session: AsyncSession) -> list[str]:
    """
    Verify all expected templates exist in the database.

    Returns:
        List of missing template slugs
    """
    from sqlalchemy import select

    expected_slugs = [t["slug"] for t in TEMPLATES]
    result = await session.execute(select(PipelineTemplate.slug))
    existing_slugs = list(result.scalars().all())

    missing = [s for s in expected_slugs if s not in existing_slugs]
    return missing
