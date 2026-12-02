"""phase 2: hours, leave status

Revision ID: 20251128_0003
Revises: 20251128_0002
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20251128_0003"
down_revision: Union[str, Sequence[str], None] = "20251128_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE token_status ADD VALUE IF NOT EXISTS 'left'")
    op.add_column("venues", sa.Column("timezone", sa.String(length=64), nullable=False, server_default="Asia/Kolkata"))
    op.add_column("venues", sa.Column("opens_at", sa.Time(), nullable=True))
    op.add_column("venues", sa.Column("closes_at", sa.Time(), nullable=True))


def downgrade() -> None:
    op.drop_column("venues", "closes_at")
    op.drop_column("venues", "opens_at")
    op.drop_column("venues", "timezone")
    # PostgreSQL cannot remove enum values easily; left remains on downgrade.