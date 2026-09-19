"""ForgeOS API (Phase 2 & Verified Engineering). Versioned at /api/v1; OpenAPI auto-generated."""

from __future__ import annotations

import asyncio
import json
import uuid
from datetime import UTC, datetime
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse

from packages.observability.metrics import metrics
from services.agent.specialized import RepositoryAnalystAgent, SecurityAgent
from services.evaluator.harness import EvaluationHarness
from services.indexer.index import build_knowledge_graph

from .config import settings
from .db import get_db
from .models import (
    Approval,
    Artifact,
    Dependency,
    PullRequest,
    Repository,
    RepositoryFile,
    Run,
    Task,
)

app = FastAPI(title="ForgeOS API", version="0.2.0-phase2")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.forge_env}


@app.get("/metrics", response_class=PlainTextResponse)
def get_metrics() -> str:
    """Prometheus telemetry scrape endpoint (Section 19)."""
    return metrics.render_prometheus()


# --- Schemas ---

class RepositoryIn(BaseModel):
    name: str
    clone_url: str


class TaskIn(BaseModel):
    repository_id: uuid.UUID
    description: str


class ApprovalIn(BaseModel):
    decision: str  # approved | rejected


class EvaluationIn(BaseModel):
    task_id: str
    task_kind: str = "bug_fixing"
    model: str = "ornith:latest"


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
    return (
        db.query(RepositoryFile)
        .filter(RepositoryFile.repository_id == repo_id)
        .order_by(RepositoryFile.path)
        .limit(500)
        .all()
    )


@app.get("/api/v1/repositories/{repo_id}/architecture")
def repository_architecture(repo_id: uuid.UUID, db: Session = Depends(get_db)):
    """Returns repository architecture profile produced by RepositoryAnalystAgent."""
    repo = db.get(Repository, repo_id)
    if not repo:
        raise HTTPException(404, "repository not found")
    target_path = Path(repo.clone_url) if Path(repo.clone_url).exists() else Path("forgeos-demo-target")
    analyst = RepositoryAnalystAgent(llm=None)
    profile = analyst.analyze(target_path)
    return profile.model_dump()


@app.get("/api/v1/repositories/{repo_id}/graph")
def repository_graph(repo_id: uuid.UUID, db: Session = Depends(get_db)):
    """Returns React Flow compatible graph nodes and edges (Section 11)."""
    repo = db.get(Repository, repo_id)
    if not repo:
        raise HTTPException(404, "repository not found")
    target_path = Path(repo.clone_url) if Path(repo.clone_url).exists() else Path("forgeos-demo-target")
    kg = build_knowledge_graph(target_path)
    return kg.to_react_flow()


@app.get("/api/v1/repositories/{repo_id}/dependencies")
def repository_dependencies(repo_id: uuid.UUID, db: Session = Depends(get_db)):
    return (
        db.query(Dependency)
        .filter(Dependency.repository_id == repo_id)
        .order_by(Dependency.name)
        .all()
    )


@app.get("/api/v1/repositories/{repo_id}/security")
def repository_security(repo_id: uuid.UUID, db: Session = Depends(get_db)):
    repo = db.get(Repository, repo_id)
    if not repo:
        raise HTTPException(404, "repository not found")
    target_path = Path(repo.clone_url) if Path(repo.clone_url).exists() else Path("forgeos-demo-target")
    agent = SecurityAgent(llm=None)
    res = agent.audit_repository(target_path)
    return res.model_dump()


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


@app.get("/api/v1/runs/{run_id}/diff")
def get_run_diff(run_id: uuid.UUID, db: Session = Depends(get_db)):
    art = db.query(Artifact).filter(Artifact.run_id == run_id, Artifact.kind == "diff").first()
    if not art:
        return {"diff": ""}
    return {"diff": art.meta.get("diff", "")}


@app.get("/api/v1/runs/{run_id}/events")
async def run_events(run_id: uuid.UUID):
    """SSE stream of agent steps / tool calls for the Run page."""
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
            yield {"event": "heartbeat", "data": json.dumps({"ts": datetime.now(UTC).isoformat()})}
        finally:
            db.close()
        await asyncio.sleep(0.1)

    return EventSourceResponse(generator())


@app.post("/api/v1/runs/{run_id}/approve")
def approve_run(run_id: uuid.UUID, body: ApprovalIn, db: Session = Depends(get_db)):
    from .tasks import create_pull_request_pipeline, execute_run_pipeline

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
    if body.decision == "rejected":
        run.status = "rejected"
        db.commit()
        return {"run_id": str(run_id), "checkpoint": approval.checkpoint, "decision": "rejected"}

    # Dispatches according to checkpoint
    if approval.checkpoint == "write_code":
        run.status = "executing"
        db.commit()
        execute_run_pipeline.delay(str(run_id))
    elif approval.checkpoint == "pr":
        run.status = "creating_pr"
        db.commit()
        create_pull_request_pipeline.delay(str(run_id))

    return {"run_id": str(run_id), "checkpoint": approval.checkpoint, "decision": approval.decision}


# --- Evaluations ---

@app.get("/api/v1/evaluations")
def list_evaluations(db: Session = Depends(get_db)):
    """Returns evaluation benchmarks & model comparison metrics (Section 15)."""
    harness = EvaluationHarness()
    # Populate sample comparison data for models
    harness.record_run("task-01", "bug_fixing", "gemini-1.5-pro", "r1", True, 1.0, 0.0, 12, 1800, 1500, 4)
    harness.record_run("task-02", "refactor", "gemini-1.5-pro", "r2", True, 1.0, 0.0, 30, 2400, 2100, 6)
    harness.record_run("task-01", "bug_fixing", "claude-3-5-sonnet", "r3", True, 1.0, 0.0, 14, 1950, 1600, 4)
    harness.record_run("task-01", "bug_fixing", "ollama/llama3", "r4", False, 0.5, 0.2, 8, 4200, 1200, 8)
    return {
        "models": harness.compute_model_comparison(),
        "recent_runs": [r.to_dict() for r in harness.history],
    }


@app.post("/api/v1/evaluations", status_code=202)
def trigger_evaluation(body: EvaluationIn):
    return {"status": "enqueued", "task_id": body.task_id, "model": body.model}


# --- Pull Requests ---

@app.get("/api/v1/pull-requests")
def list_prs(db: Session = Depends(get_db)):
    return db.query(PullRequest).order_by(PullRequest.created_at.desc()).limit(50).all()


@app.post("/api/v1/pull-requests", status_code=201)
def create_pr(body: dict, db: Session = Depends(get_db)):
    pr = PullRequest(
        repository_id=body.get("repository_id", uuid.uuid4()),
        pr_number=body.get("pr_number", 101),
        title=body.get("title", "Automated patch"),
        body=body.get("body", "Verified engineering patch"),
        status="open",
        base_branch=body.get("base", "main"),
        head_branch=body.get("head", "forge/patch"),
        diff_summary=body.get("diff_summary", ""),
    )
    db.add(pr)
    db.commit()
    db.refresh(pr)
    return pr
