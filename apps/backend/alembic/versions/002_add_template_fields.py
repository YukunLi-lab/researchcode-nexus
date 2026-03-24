"""Add scientific template fields

Revision ID: 002_add_template_fields
Revises: 001_initial
Create Date: 2024-01-02 00:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers
revision: str = "002_add_template_fields"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add new columns to pipeline_templates
    op.add_column(
        "pipeline_templates",
        sa.Column("domain", sa.String(100), server_default="physics", nullable=False),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("scientific_fields", sa.JSON(), nullable=True),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("difficulty", sa.String(20), server_default="intermediate", nullable=False),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("is_verified", sa.Boolean(), server_default="0", nullable=False),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("version", sa.String(20), server_default="1.0.0", nullable=False),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("min_api_version", sa.String(20), server_default="1.0.0", nullable=False),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("author", sa.String(255), server_default="ResearchCode Team", nullable=False),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("source_url", sa.String(500), nullable=True),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("required_packages", sa.JSON(), nullable=True),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("example_input", sa.JSON(), nullable=True),
    )
    op.add_column(
        "pipeline_templates",
        sa.Column("expected_output_description", sa.Text(), nullable=True),
    )

    # Add category index if not exists
    op.create_index("ix_pipeline_templates_category", "pipeline_templates", ["category"])


def downgrade() -> None:
    op.drop_index("ix_pipeline_templates_category", "pipeline_templates")
    op.drop_column("pipeline_templates", "expected_output_description")
    op.drop_column("pipeline_templates", "example_input")
    op.drop_column("pipeline_templates", "required_packages")
    op.drop_column("pipeline_templates", "source_url")
    op.drop_column("pipeline_templates", "author")
    op.drop_column("pipeline_templates", "min_api_version")
    op.drop_column("pipeline_templates", "version")
    op.drop_column("pipeline_templates", "is_verified")
    op.drop_column("pipeline_templates", "difficulty")
    op.drop_column("pipeline_templates", "scientific_fields")
    op.drop_column("pipeline_templates", "domain")
