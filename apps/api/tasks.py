"""Celery tasks: index / run-plan / execute-verify. HTTP enqueues; workers execute."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from apps.api.celery_app import celery
from apps.api.config import settings


@celery.task(name="forgeos.index_repository")
def index_repository(repository_id: str, clone_url: str) -> dict:
    import sys
    sys.path.insert(0, "/app")
    from services.github.client import GitHubClient
    from services.indexer.index import index_directory

    from apps.api.db import SessionLocal
    from apps.api.models import Repository, RepositoryFile, Symbol

    workdir = tempfile.mkdtemp(prefix="forge-index-")
    GitHubClient(token=settings.github_pat).clone(clone_url, workdir)
    files = index_directory(workdir)
    db = SessionLocal()
    try:
        repo = db.get(Repository, repository_id)
        for f in files:
            row = RepositoryFile(repository_id=repository_id, path=f.path,
                                 language=f.language, content_hash=f.content_hash)
            db.add(row)
            db.flush()
            for s in f.symbols:
                db.add(Symbol(repository_id=repository_id, file_id=row.id, kind=s["kind"],
                              name=s["name"], line_start=s["line_start"], line_end=s["line_end"]))
        if repo:
            repo.index_status = "ready"
        db.commit()
    finally:
        db.close()
    return {"files": len(files), "symbols": sum(len(f.symbols) for f in files)}


@celery.task(name="forgeos.run_task")
def run_task(run_id: str) -> dict:
    """Planner → approval gate → coding loop → sandbox verify. M1 linear flow."""
    import sys
    sys.path.insert(0, "/app")
    from apps.api.db import SessionLocal
    from apps.api.models import AgentStep, Approval, Run, Task
    from services.agent.core import LLMClient, ModelProvider, PlannerAgent

    db = SessionLocal()
    try:
        run = db.get(Run, run_id)
        task = db.get(Task, run.task_id)
        provider = ModelProvider(base_url=settings.llm_base_url, api_key=settings.llm_api_key,
                                 model=settings.llm_model, timeout_s=settings.llm_timeout_s)
        plan, usage = PlannerAgent(LLMClient(provider)).plan(
            task.description, repo_context=f"repository_id={task.repository_id}")
        run.plan = plan.model_dump()
        db.add(AgentStep(run_id=run.id, agent="planner", kind="plan", payload=run.plan))
        db.add(Approval(run_id=run.id, checkpoint="write_code", decision="pending"))
        run.status = "awaiting_approval"
        db.commit()
        return {"run_id": run_id, "status": run.status, "usage": usage}
    finally:
        db.close()
