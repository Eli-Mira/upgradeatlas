"""add_fk_indexes

Revision ID: 9c1e7f4a2b3d
Revises: 50e4c8c91173
Create Date: 2026-12-21 00:00:00.000000

Postgres does not index foreign key columns automatically, so every FK
lookup (joins, ON DELETE checks, ORM relationship loads) was a sequential
scan. Columns already covered by a primary key or a unique index are
skipped:
  - favorites.user_id/sku_id, saved_comparison_items.comparison_id/sku_id
    (composite primary keys)
  - ram_configurations.sku_id (unique)
  - laptop_families.brand_id, laptop_variants.family_id,
    storage_slots.sku_id, compatibility_assertions.sku_id
    (leading columns of composite unique constraints)
"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "9c1e7f4a2b3d"
down_revision: Union[str, Sequence[str], None] = "50e4c8c91173"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


FK_INDEXES: tuple[tuple[str, str], ...] = (
    ("laptop_skus", "variant_id"),
    ("laptop_skus", "cpu_id"),
    ("laptop_skus", "gpu_id"),
    ("laptop_skus", "display_id"),
    ("retailer_offers", "sku_id"),
    ("retailer_offers", "retailer_id"),
    ("retailer_offers", "source_id"),
    ("offer_price_observations", "offer_id"),
    ("offer_price_observations", "source_id"),
    ("evidence", "source_id"),
    ("evidence", "reviewer_id"),
    ("evidence", "superseded_by"),
    ("conflict_flags", "resolved_by"),
    ("ram_configurations", "evidence_id"),
    ("storage_slots", "evidence_id"),
    ("compatibility_assertions", "component_class_id"),
    ("compatibility_assertions", "evidence_id"),
    ("compatibility_assertions", "reviewed_by"),
    ("saved_comparisons", "user_id"),
    ("recommendation_sessions", "user_id"),
    ("audit_events", "actor_id"),
)


def upgrade() -> None:
    """Upgrade schema."""
    for table, column in FK_INDEXES:
        op.create_index(f"ix_{table}_{column}", table, [column])


def downgrade() -> None:
    """Downgrade schema."""
    for table, column in reversed(FK_INDEXES):
        op.drop_index(f"ix_{table}_{column}", table_name=table)
