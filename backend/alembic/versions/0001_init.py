"""initial UML schema

Revision ID: 0001
Revises:
Create Date: 2026-05-16
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "uml_diagrams",
        sa.Column("diagram_id", sa.String(64), primary_key=True),
        sa.Column("project_id", sa.String(64), nullable=False, index=True),
        sa.Column("diagram_name", sa.String(255), nullable=False),
        sa.Column("diagram_type", sa.String(32), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_table(
        "uml_nodes",
        sa.Column("diagram_id", sa.String(64), primary_key=True),
        sa.Column("node_id", sa.String(64), primary_key=True),
        sa.Column("node_type", sa.String(64), nullable=False),
        sa.Column("node_name", sa.String(255), nullable=False),
        sa.Column("properties", JSONB, nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("x", sa.Float, nullable=False, server_default="0"),
        sa.Column("y", sa.Float, nullable=False, server_default="0"),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["diagram_id"], ["uml_diagrams.diagram_id"], ondelete="CASCADE"
        ),
    )
    op.create_table(
        "uml_edges",
        sa.Column("diagram_id", sa.String(64), primary_key=True),
        sa.Column("edge_id", sa.String(128), primary_key=True),
        sa.Column("source_node_id", sa.String(64), nullable=False),
        sa.Column("target_node_id", sa.String(64), nullable=False),
        sa.Column("relation_type", sa.String(64), nullable=False),
        sa.Column("label", sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(
            ["diagram_id"], ["uml_diagrams.diagram_id"], ondelete="CASCADE"
        ),
    )


def downgrade() -> None:
    op.drop_table("uml_edges")
    op.drop_table("uml_nodes")
    op.drop_table("uml_diagrams")
