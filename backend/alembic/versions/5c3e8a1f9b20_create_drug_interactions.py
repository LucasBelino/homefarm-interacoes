"""create drug interactions and medication ingredients

Revision ID: 5c3e8a1f9b20
Revises: 2016a29d026d
Create Date: 2026-12-01 19:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "5c3e8a1f9b20"
down_revision: str | Sequence[str] | None = "2016a29d026d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "medication_ingredients",
        sa.Column("registration_number", sa.String(length=20), nullable=False),
        sa.Column("drug_id", sa.String(length=30), nullable=False),
        sa.Column("drug_name", sa.String(length=120), nullable=False),
        sa.PrimaryKeyConstraint("registration_number", "drug_id"),
    )
    op.create_table(
        "drug_interactions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("drug_a", sa.String(length=30), nullable=False),
        sa.Column("drug_b", sa.String(length=30), nullable=False),
        sa.Column("name_a", sa.String(length=120), nullable=False),
        sa.Column("name_b", sa.String(length=120), nullable=False),
        sa.Column("severity", sa.String(length=20), nullable=False),
        sa.Column("source", sa.String(length=20), nullable=False),
        sa.Column("probability", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("drug_a", "drug_b", name="uq_drug_interaction_pair"),
    )
    op.create_index("ix_drug_interactions_drug_b", "drug_interactions", ["drug_b"])


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_drug_interactions_drug_b", table_name="drug_interactions")
    op.drop_table("drug_interactions")
    op.drop_table("medication_ingredients")
