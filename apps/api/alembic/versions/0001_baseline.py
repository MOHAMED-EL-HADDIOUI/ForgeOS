"""M1 baseline: enable pgvector + create all domain tables from models metadata."""

from alembic import op

revision = "0001_baseline"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from apps.api.models import Base

    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from apps.api.models import Base

    Base.metadata.drop_all(bind=op.get_bind())
