"""timezone_aware_timestamps

Revision ID: 4d8b2a6c9e1f
Revises: 9c1e7f4a2b3d
Create Date: 2026-12-21 00:00:00.000000

Align the remaining naive timestamp columns with the rest of the schema
(DateTime(timezone=True)).
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "4d8b2a6c9e1f"
down_revision: Union[str, Sequence[str], None] = "9c1e7f4a2b3d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


TIMESTAMP_COLUMNS: tuple[tuple[str, str, bool], ...] = (
    ("users", "deleted_at", True),
    ("compatibility_assertions", "reviewed_at", True),
    ("retailer_offers", "observed_at", True),
    ("retailer_offers", "recorded_at", False),
    ("offer_price_observations", "observed_at", False),
)


def upgrade() -> None:
    """Upgrade schema."""
    for table, column, nullable in TIMESTAMP_COLUMNS:
        op.alter_column(
            table,
            column,
            existing_type=sa.DateTime(),
            type_=sa.DateTime(timezone=True),
            existing_nullable=nullable,
        )


def downgrade() -> None:
    """Downgrade schema."""
    for table, column, nullable in reversed(TIMESTAMP_COLUMNS):
        op.alter_column(
            table,
            column,
            existing_type=sa.DateTime(timezone=True),
            type_=sa.DateTime(),
            existing_nullable=nullable,
        )
