"""ForgeOS API (M1 vertical slice). Versioned at /api/v1; OpenAPI auto-generated."""

from __future__ import annotations

import asyncio
import json
import uuid
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import Approval, Repository, Run, Task

app = FastAPI(title="ForgeOS API", version="0.1.0-m1")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.forge_env}


# --- Schemas ---

class RepositoryIn(BaseModel):
    name: str
    clone_url: str


class TaskIn(BaseModel):
    repository_id: uuid.UUID
    description: str


class ApprovalIn(BaseModel):
    decision: str  # approved | rejected


# --- Repositories ---

@app.get("/api/v1/repositories")
def list_repositories(db: Session = Depends(get_db)):
    return db.query(Repository).order_by(Repository.created_at.desc()).limit(50).all()


@app.post("/api/v1/repositories", status_code=201)
def create_repository(body: RepositoryIn, db: Session = Depends(get_db)):
    repo = Repository(name=body.name, clone_url=body.clone_url)
    db.add(repo)
    db.commit()
    db.refresh(repo)
    return repo


@app.post("/api/v1/repositories/{repo_id}/index", status_code=202)
def index_repository(repo_id: uuid.UUID, db: Session = Depends(get_db)):
    from .tasks import index_repository as index_task

    repo = db.get(Repository, repo_id)
    if not repo:
        raise HTTPException(404, "repository not found")
    repo.index_status = "indexing"
    db.commit()
    index_task.delay(str(repo.id), repo.clone_url)
    return {"status": "indexing"}


@app.get("/api/v1/repositories/{repo_id}/files")
def repository_files(repo_id: uuid.UUID, db: Session = Depends(get_db)):
    from .models import RepositoryFile

    return (
        db.query(RepositoryFile)
        .filter(RepositoryFile.repository_id == repo_id)
        .order_by(RepositoryFile.path)
        .limit(500)
        .all()
    )


# --- Tasks & runs ---

@app.post("/api/v1/tasks", status_code=201)
def create_task(body: TaskIn, db: Session = Depends(get_db)):
    task = Task(repository_id=body.repository_id, description=body.description)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.get("/api/v1/tasks/{task_id}")
def get_task(task_id: uuid.UUID, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "task not found")
    return task


@app.post("/api/v1/tasks/{task_id}/run", status_code=202)
def run_task_endpoint(task_id: uuid.UUID, db: Session = Depends(get_db)):
    from .tasks import run_task as run_task_job

    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "task not found")
    run = Run(task_id=task.id, status="queued")
    db.add(run)
    db.commit()
    db.refresh(run)
    run_task_job.delay(str(run.id))
    return run


@app.get("/api/v1/runs/{run_id}")
def get_run(run_id: uuid.UUID, db: Session = Depends(get_db)):
    run = db.get(Run, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    return run


@app.get("/api/v1/runs/{run_id}/events")
async def run_events(run_id: uuid.UUID):
    """SSE stream of agent steps / tool calls for the Run page (M1: poll-then-push)."""

    async def generator():
        from .db import SessionLocal
        from .models import AgentStep, ToolCall

        db = SessionLocal()
        try:
            steps = db.query(AgentStep).filter(AgentStep.run_id == run_id).order_by(AgentStep.created_at).all()
            for s in steps:
                yield {"event": "agent_step", "data": json.dumps({"agent": s.agent, "kind": s.kind})}
            tools = db.query(ToolCall).filter(ToolCall.run_id == run_id).order_by(ToolCall.created_at).all()
            for t in tools:
                yield {"event": "tool_call",
                       "data": json.dumps({"tool": t.tool, "success": t.success})}
            yield {"event": "heartbeat", "data": json.dumps({"ts": datetime.utcnow().isoformat()})}
        finally:
            db.close()
        await asyncio.sleep(0.1)

    return EventSourceResponse(generator())


@app.post("/api/v1/runs/{run_id}/approve")
def approve_run(run_id: uuid.UUID, body: ApprovalIn, db: Session = Depends(get_db)):
    if body.decision not in ("approved", "rejected"):
        raise HTTPException(422, "decision must be approved|rejected")
    run = db.get(Run, run_id)
    if not run:
        raise HTTPException(404, "run not found")
    approval = (
        db.query(Approval).filter(Approval.run_id == run_id, Approval.decision == "pending")
        .order_by(Approval.created_at).first()
    )
    if not approval:
        raise HTTPException(409, "no pending approval checkpoint")
    approval.decision = body.decision
    run.status = "running" if body.decision == "approved" else "failed"
    db.commit()
    return {"run_id": str(run_id), "checkpoint": approval.checkpoint, "decision": approval.decision}


# --- Executions / PRs (M1: log view + PR creation entry) ---

@app.get("/api/v1/executions/{execution_id}/logs")
def execution_logs(execution_id: uuid.UUID, db: Session = Depends(get_db)):
    from .models import Execution

    exc = db.get(Execution, execution_id)
    if not exc:
        raise HTTPException(404, "execution not found")
    return {"execution_id": str(execution_id), "status": exc.status, "logs_uri": exc.logs_uri}


@app.get("/api/v1/pull-requests")
def list_prs() -> list:
    return []  # Phase 2 persists PR refs; M1 creates them via the GitHub client.


@app.post("/api/v1/pull-requests", status_code=201)
def create_pr(body: dict):
    # M1: executed server-side by the run pipeline after PR approval checkpoint.
    return {"status": "queued", "request": {k: body.get(k) for k in ("base", "head", "title")}}
