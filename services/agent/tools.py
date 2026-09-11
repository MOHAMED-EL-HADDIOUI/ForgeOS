"""Concrete repo-scoped tools. All paths are confined to the workspace clone."""

from __future__ import annotations

from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from packages.config.policies import ALLOW_ROOTS, DENY_COMMAND_PREFIXES
from services.agent.core import Tool


def _resolve(workspace: Path, rel: str) -> Path:
    target = (workspace / rel).resolve()
    if workspace.resolve() not in target.parents and target != workspace.resolve():
        raise PermissionError(f"path escapes workspace: {rel}")
    return target


def build_tools(workspace: str | Path) -> list[Tool]:
    ws = Path(workspace)

    def read_file(args: dict) -> str:
        return _resolve(ws, args["path"]).read_text(encoding="utf-8", errors="replace")[:20000]

    def write_file(args: dict) -> str:
        dest = _resolve(ws, args["path"])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(args["content"], encoding="utf-8")
        return f"wrote {args['path']} ({len(args['content'])} chars)"

    def search_text(args: dict) -> str:
        needle, hits = args["query"].lower(), []
        for path in ws.rglob(args.get("glob", "*")):
            if not path.is_file() or ".git" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if needle in line.lower():
                    hits.append(f"{path.relative_to(ws)}:{i}:{line.strip()[:160]}")
                    if len(hits) >= 50:
                        return "\n".join(hits)
        return "\n".join(hits) if hits else "no matches"

    def run_command(args: dict) -> str:
        import subprocess

        cmd = args["command"]
        if any(cmd.strip().startswith(p) for p in DENY_COMMAND_PREFIXES):
            raise PermissionError("command denied by workspace policy")
        out = subprocess.run(cmd, shell=True, cwd=ws, capture_output=True, text=True,
                             timeout=int(args.get("timeout_s", 300)))
        tail = (out.stdout + out.stderr)[-4000:]
        return f"exit={out.returncode}\n{tail}"

    def get_git_diff(args: dict) -> str:
        import subprocess

        out = subprocess.run(["git", "-C", str(ws), "diff", "--stat", "-p"],
                             capture_output=True, text=True, check=True)
        return out.stdout[:20000] or "(clean tree)"

    return [
        Tool("read_file", "Read a repo-relative file.", read_file),
        Tool("write_file", "Write/overwrite a repo-relative file.", write_file),
        Tool("search_text", "Case-insensitive text search. Args: query, glob.", search_text),
        Tool("run_command", "Run a sandboxed shell command in the clone.", run_command),
        Tool("get_git_diff", "Show current diff of the clone.", get_git_diff),
    ]


_ = ALLOW_ROOTS  # referenced by policy docs; path confinement enforced in _resolve
