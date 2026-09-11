"""M1 DB smoke: list tables + confirm pgvector extension. Run from repo root."""

import sqlalchemy as sa

e = sa.create_engine("postgresql+psycopg://forgeos:change-me-in-.env@127.0.0.1:5432/forgeos")
with e.connect() as c:
    tables = [t[0] for t in c.execute(
        sa.text("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1"))]
    print("tables:", len(tables))
    print(tables)
    print("pgvector:", c.execute(sa.text("SELECT count(*) FROM pg_extension WHERE extname='vector'")).scalar())
