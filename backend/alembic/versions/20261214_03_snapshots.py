"""Store private daily dashboard observations."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = "20261214_03"
down_revision = "20261213_02"


def upgrade() -> None:
    op.create_table(
        "snapshots",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("day", sa.Date, nullable=False),
        sa.Column("taken_at", sa.DateTime(timezone=True), nullable=False),
        *(sa.Column(name, sa.Integer, nullable=False) for name in (
            "followers", "public_repos", "private_repos", "total_stars", "total_forks",
            "contributions_year", "private_contributions",
        )),
        sa.Column("languages", JSONB, nullable=False),
        sa.UniqueConstraint("user_id", "day", name="uq_snapshots_user_day"),
    )
    op.execute("ALTER TABLE public.snapshots ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.drop_table("snapshots")
