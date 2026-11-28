"""initial_schema

Revision ID: 20251128_0001
Revises:
Create Date: 2025-11-28
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20251128_0001"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        DO $$ BEGIN
            CREATE TYPE venue_category AS ENUM ('clinic', 'lab', 'salon');
        EXCEPTION
            WHEN duplicate_object THEN NULL;
        END $$;
        """
    )
    op.execute(
        """
        DO $$ BEGIN
            CREATE TYPE token_status AS ENUM (
                'waiting', 'alerted', 'serving', 'held', 'done', 'no_show'
            );
        EXCEPTION
            WHEN duplicate_object THEN NULL;
        END $$;
        """
    )

    venue_category = postgresql.ENUM(
        "clinic", "lab", "salon", name="venue_category", create_type=False
    )
    token_status = postgresql.ENUM(
        "waiting",
        "alerted",
        "serving",
        "held",
        "done",
        "no_show",
        name="token_status",
        create_type=False,
    )

    op.create_table(
        "venues",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("slug", sa.String(80), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("category", venue_category, nullable=False),
        sa.Column("average_service_minutes", sa.Integer(), nullable=False, server_default="8"),
        sa.Column("is_open", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("slug"),
    )
    op.create_index("ix_venues_slug", "venues", ["slug"])

    op.create_table(
        "counters",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "venue_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("venues.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(120), nullable=False, server_default="Main"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("last_token_number", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("current_serving_number", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("venue_id", "name", name="uq_counter_venue_name"),
    )
    op.create_index("ix_counters_venue_id", "counters", ["venue_id"])

    op.create_table(
        "tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "venue_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("venues.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "counter_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("counters.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("token_number", sa.Integer(), nullable=False),
        sa.Column("display_code", sa.String(20), nullable=False),
        sa.Column("status", token_status, nullable=False, server_default="waiting"),
        sa.Column("customer_name", sa.String(200), nullable=False),
        sa.Column("phone", sa.String(32), nullable=False),
        sa.Column("alert_sent", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("served_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.UniqueConstraint("counter_id", "token_number", name="uq_token_counter_number"),
    )
    op.create_index("ix_tokens_venue_id", "tokens", ["venue_id"])
    op.create_index("ix_tokens_counter_id", "tokens", ["counter_id"])
    op.create_index("ix_tokens_status", "tokens", ["status"])


def downgrade() -> None:
    op.drop_table("tokens")
    op.drop_table("counters")
    op.drop_table("venues")
    op.execute("DROP TYPE IF EXISTS token_status")
    op.execute("DROP TYPE IF EXISTS venue_category")