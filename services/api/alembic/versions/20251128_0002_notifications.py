"""notifications channel

Revision ID: 20251128_0002
Revises: 20251128_0001
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20251128_0002"
down_revision: Union[str, Sequence[str], None] = "20251128_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        DO $$ BEGIN
            CREATE TYPE notification_channel AS ENUM ('whatsapp', 'sms', 'browser');
        EXCEPTION
            WHEN duplicate_object THEN NULL;
        END $$;
        """
    )
    channel = postgresql.ENUM(
        "whatsapp", "sms", "browser", name="notification_channel", create_type=False
    )
    op.add_column(
        "tokens",
        sa.Column(
            "notification_channel",
            channel,
            nullable=False,
            server_default="whatsapp",
        ),
    )
    op.add_column(
        "tokens",
        sa.Column("confirmation_sent", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )


def downgrade() -> None:
    op.drop_column("tokens", "confirmation_sent")
    op.drop_column("tokens", "notification_channel")
    op.execute("DROP TYPE IF EXISTS notification_channel")