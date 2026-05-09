"""init: curation_items + events

Revision ID: 0001
Revises:
Create Date: 2026-05-09

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "curation_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("source_id", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("category", sa.Text(), nullable=False),
        sa.Column("impact_amount", sa.Numeric(), nullable=True),
        sa.Column("impact_unit", sa.Text(), nullable=False, server_default="KRW"),
        sa.Column("cta_label", sa.Text(), nullable=False),
        sa.Column("cta_url", sa.Text(), nullable=False),
        sa.Column("canonical_hash", sa.Text(), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.CheckConstraint(
            "category IN ('government_grant','side_income','tax','investment')",
            name="curation_items_category_check",
        ),
    )
    op.create_index(
        "curation_items_source_canonical_idx",
        "curation_items",
        ["source_id", "canonical_hash"],
    )

    op.create_table(
        "events",
        sa.Column("id", sa.BigInteger(), primary_key=True),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("user_id", sa.String(), nullable=True),
        sa.Column(
            "occurred_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index(
        "events_type_time_idx",
        "events",
        ["event_type", sa.text("occurred_at DESC")],
    )


def downgrade() -> None:
    op.drop_index("events_type_time_idx", table_name="events")
    op.drop_table("events")
    op.drop_index("curation_items_source_canonical_idx", table_name="curation_items")
    op.drop_table("curation_items")
