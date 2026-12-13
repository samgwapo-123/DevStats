"""Restrict user credentials to the backend database owner."""

from alembic import op

revision = "20261213_02"
down_revision = "20261213_01"


def upgrade() -> None:
    # No browser role should access this table through Supabase's Data API.
    op.execute("ALTER TABLE public.users ENABLE ROW LEVEL SECURITY")


def downgrade() -> None:
    op.execute("ALTER TABLE public.users DISABLE ROW LEVEL SECURITY")
