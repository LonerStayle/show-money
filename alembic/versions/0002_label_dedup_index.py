"""label dedup lookup index

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-09

Adds a partial index on `events` to make the 24h label-dedup SELECT in
`events_writer` fast: WHERE event_type='feedback_label' AND payload->>'item_id' = $1
AND user_id = $2 AND occurred_at > now() - interval '24h'.

Postgres does not support time-window UNIQUE constraints, so dedup itself stays
at the application layer (events_writer); this index just keeps the lookup cheap.
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "events_label_lookup_idx",
        "events",
        [sa.text("(payload->>'item_id')"), "user_id", sa.text("occurred_at DESC")],
        postgresql_where=sa.text("event_type = 'feedback_label'"),
    )


def downgrade() -> None:
    op.drop_index("events_label_lookup_idx", table_name="events")
