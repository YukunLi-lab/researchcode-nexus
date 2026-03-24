"""Initial migration: create all tables

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Users table
    op.create_table(
        "users",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, index=True),
        sa.Column("username", sa.String(100), unique=True, index=True),
        sa.Column("full_name", sa.String(255)),
        sa.Column("avatar_url", sa.String(500)),
        sa.Column("hashed_password", sa.String(255)),
        sa.Column("github_id", sa.String(100), unique=True, index=True),
        sa.Column("role", sa.String(50), server_default="researcher"),
        sa.Column("is_active", sa.Boolean(), server_default="1"),
        sa.Column("is_superuser", sa.Boolean(), server_default="0"),
        sa.Column("institution", sa.String(255)),
        sa.Column("orcid", sa.String(19)),
        sa.Column("bio", sa.String(1000)),
        sa.Column("preferences", sa.JSON()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )

    # API Keys table
    op.create_table(
        "api_keys",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(100)),
        sa.Column("key_hash", sa.String(255), unique=True, index=True),
        sa.Column("prefix", sa.String(8)),
        sa.Column("user_id", sa.String(), sa.ForeignKey("users.id"), index=True),
        sa.Column("expires_at", sa.DateTime()),
        sa.Column("last_used_at", sa.DateTime()),
        sa.Column("is_active", sa.Boolean(), server_default="1"),
        sa.Column("scopes", sa.ARRAY(sa.String())),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )

    # Pipeline Templates table
    op.create_table(
        "pipeline_templates",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(255), unique=True, index=True),
        sa.Column("slug", sa.String(100), unique=True, index=True),
        sa.Column("description", sa.String(2000)),
        sa.Column("category", sa.String(100)),
        sa.Column("graph_definition", sa.JSON()),
        sa.Column("default_settings", sa.JSON()),
        sa.Column("use_count", sa.Integer(), server_default="0"),
        sa.Column("is_featured", sa.Boolean(), server_default="0"),
        sa.Column("is_public", sa.Boolean(), server_default="1"),
        sa.Column("author_id", sa.String()),
        sa.Column("tags", sa.ARRAY(sa.String())),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )

    # Pipelines table
    op.create_table(
        "pipelines",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(255)),
        sa.Column("description", sa.String(2000)),
        sa.Column("graph_definition", sa.JSON()),
        sa.Column("status", sa.String(50), server_default="draft"),
        sa.Column("owner_id", sa.String(), sa.ForeignKey("users.id"), index=True),
        sa.Column("template_id", sa.String(), sa.ForeignKey("pipeline_templates.id"), index=True),
        sa.Column("github_repo_url", sa.String(500)),
        sa.Column("github_commit_sha", sa.String(40)),
        sa.Column("provenance_root_id", sa.String()),
        sa.Column("settings", sa.JSON()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_pipelines_owner_id_status", "pipelines", ["owner_id", "status"])

    # Agent Nodes table
    op.create_table(
        "agent_nodes",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("pipeline_id", sa.String(), sa.ForeignKey("pipelines.id"), index=True),
        sa.Column("node_type", sa.String(100)),
        sa.Column("label", sa.String(255)),
        sa.Column("position_x", sa.Float()),
        sa.Column("position_y", sa.Float()),
        sa.Column("config", sa.JSON()),
        sa.Column("input_ports", sa.JSON()),
        sa.Column("output_ports", sa.JSON()),
        sa.Column("condition", sa.String(500)),
        sa.Column("status", sa.String(50), server_default="pending"),
        sa.Column("last_run_id", sa.String()),
        sa.Column("last_output", sa.JSON()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )

    # Pipeline Runs table
    op.create_table(
        "pipeline_runs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("pipeline_id", sa.String(), sa.ForeignKey("pipelines.id"), index=True),
        sa.Column("status", sa.String(50), server_default="pending"),
        sa.Column("started_at", sa.DateTime()),
        sa.Column("completed_at", sa.DateTime()),
        sa.Column("triggered_by", sa.String(100)),
        sa.Column("session_id", sa.String(), sa.ForeignKey("collaborative_sessions.id"), index=True),
        sa.Column("prompt_snapshot", sa.String(5000)),
        sa.Column("result_summary", sa.JSON()),
        sa.Column("metrics", sa.JSON()),
        sa.Column("cpu_seconds", sa.Float()),
        sa.Column("memory_mb_max", sa.Float()),
        sa.Column("error_message", sa.String(2000)),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_pipeline_runs_pipeline_id_status", "pipeline_runs", ["pipeline_id", "status"])

    # Pipeline Run Nodes table
    op.create_table(
        "pipeline_run_nodes",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("run_id", sa.String(), sa.ForeignKey("pipeline_runs.id"), index=True),
        sa.Column("node_id", sa.String(), sa.ForeignKey("agent_nodes.id"), index=True),
        sa.Column("status", sa.String(50), server_default="pending"),
        sa.Column("started_at", sa.DateTime()),
        sa.Column("completed_at", sa.DateTime()),
        sa.Column("output", sa.JSON()),
        sa.Column("error_message", sa.String(2000)),
        sa.Column("tokens_used", sa.Integer()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_pipeline_run_nodes_run_id_node_id", "pipeline_run_nodes", ["run_id", "node_id"])

    # Artifacts table
    op.create_table(
        "artifacts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(255)),
        sa.Column("description", sa.String(2000)),
        sa.Column("artifact_type", sa.String(50)),
        sa.Column("version", sa.String(100)),
        sa.Column("dvc_checksum", sa.String(255), index=True),
        sa.Column("storage_path", sa.String(1000)),
        sa.Column("storage_url", sa.String(1000)),
        sa.Column("size_bytes", sa.BigInteger()),
        sa.Column("mime_type", sa.String(100)),
        sa.Column("content_hash", sa.String(64)),
        sa.Column("run_id", sa.String(), sa.ForeignKey("pipeline_runs.id"), index=True),
        sa.Column("tags", sa.ARRAY(sa.String())),
        sa.Column("metadata", sa.JSON()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_artifacts_run_id_type", "artifacts", ["run_id", "artifact_type"])
    op.create_index("ix_artifacts_name_version", "artifacts", ["name", "version"])

    # Provenance Logs table
    op.create_table(
        "provenance_logs",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("activity_type", sa.String(100)),
        sa.Column("entity_id", sa.String(255), index=True),
        sa.Column("activity_id", sa.String(255), index=True),
        sa.Column("agent_id", sa.String(255), index=True),
        sa.Column("attributes", sa.JSON()),
        sa.Column("pipeline_id", sa.String(), sa.ForeignKey("pipelines.id"), index=True),
        sa.Column("run_id", sa.String(), sa.ForeignKey("pipeline_runs.id"), index=True),
        sa.Column("root_id", sa.String(), index=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )
    op.create_index("ix_provenance_entity", "provenance_logs", ["entity_id"])
    op.create_index("ix_provenance_activity", "provenance_logs", ["activity_id"])
    op.create_index("ix_provenance_root", "provenance_logs", ["root_id"])

    # Collaborative Sessions table
    op.create_table(
        "collaborative_sessions",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("pipeline_id", sa.String(), sa.ForeignKey("pipelines.id"), index=True),
        sa.Column("name", sa.String(255)),
        sa.Column("is_active", sa.Boolean(), server_default="1"),
        sa.Column("awareness_state", sa.JSON()),
        sa.Column("owner_id", sa.String(), sa.ForeignKey("users.id")),
        sa.Column("participants", sa.ARRAY(sa.String())),
        sa.Column("ws_room", sa.String(255), index=True),
        sa.Column("expires_at", sa.DateTime()),
        sa.Column("created_at", sa.DateTime(), server_default=sa.text("CURRENT_TIMESTAMP")),
        sa.Column("updated_at", sa.DateTime()),
    )


def downgrade() -> None:
    op.drop_table("collaborative_sessions")
    op.drop_table("provenance_logs")
    op.drop_table("artifacts")
    op.drop_table("pipeline_run_nodes")
    op.drop_table("pipeline_runs")
    op.drop_table("agent_nodes")
    op.drop_table("pipelines")
    op.drop_table("pipeline_templates")
    op.drop_table("api_keys")
    op.drop_table("users")
