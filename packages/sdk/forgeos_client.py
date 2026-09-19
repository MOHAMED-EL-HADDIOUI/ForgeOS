"""Official ForgeOS Python SDK (Section 39).

Usage:
    from packages.sdk.forgeos_client import ForgeOS

    forge = ForgeOS(base_url="http://localhost:8000")
    task = forge.tasks.create(
        repository_id="<uuid>",
        description="Fix ZeroDivisionError when discount is 100%"
    )
    run = forge.tasks.run(task["id"])
    print(run["status"])
"""

from __future__ import annotations

from typing import Any

import httpx


class _Namespace:
    def __init__(self, client: ForgeOS) -> None:
        self._c = client


class RepositoriesNamespace(_Namespace):
    def list(self) -> list[dict[str, Any]]:
        return self._c._get("/api/v1/repositories")

    def create(self, name: str, clone_url: str) -> dict[str, Any]:
        return self._c._post("/api/v1/repositories", {"name": name, "clone_url": clone_url})

    def get_files(self, repo_id: str) -> list[dict[str, Any]]:
        return self._c._get(f"/api/v1/repositories/{repo_id}/files")

    def get_architecture(self, repo_id: str) -> dict[str, Any]:
        return self._c._get(f"/api/v1/repositories/{repo_id}/architecture")

    def get_graph(self, repo_id: str) -> dict[str, Any]:
        return self._c._get(f"/api/v1/repositories/{repo_id}/graph")

    def get_dependencies(self, repo_id: str) -> list[dict[str, Any]]:
        return self._c._get(f"/api/v1/repositories/{repo_id}/dependencies")


class TasksNamespace(_Namespace):
    def create(self, repository_id: str, description: str) -> dict[str, Any]:
        return self._c._post("/api/v1/tasks", {"repository_id": repository_id, "description": description})

    def get(self, task_id: str) -> dict[str, Any]:
        return self._c._get(f"/api/v1/tasks/{task_id}")

    def run(self, task_id: str) -> dict[str, Any]:
        return self._c._post(f"/api/v1/tasks/{task_id}/run", {})


class RunsNamespace(_Namespace):
    def get(self, run_id: str) -> dict[str, Any]:
        return self._c._get(f"/api/v1/runs/{run_id}")

    def get_diff(self, run_id: str) -> dict[str, Any]:
        return self._c._get(f"/api/v1/runs/{run_id}/diff")

    def approve(self, run_id: str, decision: str = "approved") -> dict[str, Any]:
        return self._c._post(f"/api/v1/runs/{run_id}/approve", {"decision": decision})


class EvaluationsNamespace(_Namespace):
    def list(self) -> dict[str, Any]:
        return self._c._get("/api/v1/evaluations")

    def trigger(self, task_id: str, model: str = "ornith:latest") -> dict[str, Any]:
        return self._c._post("/api/v1/evaluations", {"task_id": task_id, "model": model})


class ForgeOS:
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = "") -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.repositories = RepositoriesNamespace(self)
        self.tasks = TasksNamespace(self)
        self.runs = RunsNamespace(self)
        self.evaluations = EvaluationsNamespace(self)

    def _headers(self) -> dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["Authorization"] = f"Bearer {self.api_key}"
        return h

    def _get(self, path: str) -> Any:
        with httpx.Client(timeout=30) as client:
            resp = client.get(f"{self.base_url}{path}", headers=self._headers())
            resp.raise_for_status()
            return resp.json()

    def _post(self, path: str, payload: dict[str, Any]) -> Any:
        with httpx.Client(timeout=30) as client:
            resp = client.post(f"{self.base_url}{path}", headers=self._headers(), json=payload)
            resp.raise_for_status()
            return resp.json()
