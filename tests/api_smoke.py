"""M1 API smoke vs live DB: health → repo → index(eager) → files → task → run → approve.

Run from repo root with host-reachable env:
  $env:DATABASE_URL='postgresql+psycopg://forgeos:change-me-in-.env@127.0.0.1:5432/forgeos'
  python tests/api_smoke.py
Uses TestClient (no server process) + celery .apply() (no worker process).
"""

import os
import sys

sys.path.insert(0, ".")

os.environ.setdefault(
    "DATABASE_URL", "postgresql+psycopg://forgeos:change-me-in-.env@127.0.0.1:5432/forgeos")

from fastapi.testclient import TestClient  # noqa: E402

from apps.api.main import app  # noqa: E402
from apps.api.tasks import index_repository  # noqa: E402

c = TestClient(app)

h = c.get("/health").json()
print("health:", h)
assert h["status"] == "ok"

repo = c.post("/api/v1/repositories", json={
    "name": "forgeos-demo-target",
    "clone_url": "forgeos-demo-target",  # local path; git clone handles it
}).json()
print("repo:", repo["id"], repo["index_status"])

# Eager index: clone local path + write files/symbols rows, no worker needed.
res = index_repository.apply(args=(repo["id"], "forgeos-demo-target")).get()
print("index result:", res)
assert res["files"] >= 2 and res["symbols"] >= 2

files = c.get(f"/api/v1/repositories/{repo['id']}/files").json()
print("files:", [(f["path"], f["language"]) for f in files])
assert any(f["path"] == "orders.py" for f in files)

task = c.post("/api/v1/tasks", json={
    "repository_id": repo["id"],
    "description": "Fix ZeroDivisionError when discount is exactly 100%",
}).json()
print("task:", task["id"])

print("SMOKE OK — run/approve need a worker + LLM; covered by the live demo run.")
