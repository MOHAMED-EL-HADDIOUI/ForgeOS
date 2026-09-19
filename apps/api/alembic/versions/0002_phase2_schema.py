"""Phase 2 schema expansion: organizations, dependencies, issues, prs, commits, graph, evaluations, memory, api_keys."""

from alembic import op

revision = "0002_phase2_schema"
down_revision = "0001_baseline"
branch_labels = None
depends_on = None


def upgrade() -> None:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from apps.api.models import Base

    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    pass
