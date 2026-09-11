"""GitHub integration (M1: PAT-based, per ADR scope decision).

Covers the vertical slice: clone, branch, push, open PR, read diff/CI state.
OAuth/App auth and comments automation arrive in Phase 2/3. Secrets stay
server-side; callers never forward the PAT to the model.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass


@dataclass
class PullRequestRef:
    number: int
    url: str
    branch: str


class GitHubClient:
    def __init__(self, token: str = "") -> None:
        self._token = token

    def _authed_url(self, clone_url: str) -> str:
        if not self._token or clone_url.startswith("git@"):
            return clone_url
        # https://host/owner/repo -> https://<token>@host/owner/repo
        scheme, rest = clone_url.split("://", 1)
        return f"{scheme}://{self._token}@{rest}"

    def clone(self, clone_url: str, dest: str, branch: str | None = None) -> None:
        # Local directory ingestion (demo / tests): copy the tree when the
        # source is a plain path rather than a git repo / URL.
        if os.path.isdir(clone_url) and not clone_url.endswith(".git"):
            if not os.path.isdir(os.path.join(clone_url, ".git")):
                import shutil

                shutil.copytree(clone_url, dest, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns(".git"))
                return
        cmd = ["git", "clone", "--depth", "50", self._authed_url(clone_url), dest]
        if branch:
            cmd[3:3] = ["--branch", branch]
        subprocess.run(cmd, check=True, capture_output=True, text=True)

    def create_branch(self, repo_dir: str, branch: str, base: str = "HEAD") -> None:
        subprocess.run(["git", "-C", repo_dir, "checkout", "-b", branch, base], check=True)

    def commit_all(self, repo_dir: str, message: str) -> str:
        subprocess.run(["git", "-C", repo_dir, "add", "-A"], check=True)
        subprocess.run(["git", "-C", repo_dir, "commit", "-m", message], check=True)
        out = subprocess.run(
            ["git", "-C", repo_dir, "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        )
        return out.stdout.strip()

    def push(self, repo_dir: str, branch: str) -> None:
        subprocess.run(["git", "-C", repo_dir, "push", "-u", "origin", branch], check=True)

    def open_pr(self, repo_dir: str, *, title: str, body: str, base: str, head: str) -> PullRequestRef:
        """Opens a PR via `gh` (inherits server-side auth). Returns the PR ref."""
        out = subprocess.run(
            ["gh", "pr", "create", "--base", base, "--head", head,
             "--title", title, "--body", body],
            cwd=repo_dir, check=True, capture_output=True, text=True,
        )
        url = out.stdout.strip()
        number = int(url.rstrip("/").rsplit("/", 1)[-1]) if url else 0
        return PullRequestRef(number=number, url=url, branch=head)

    @staticmethod
    def diff(repo_dir: str, base: str = "HEAD") -> str:
        out = subprocess.run(
            ["git", "-C", repo_dir, "diff", base, "--stat", "-p"],
            check=True, capture_output=True, text=True,
        )
        return out.stdout
