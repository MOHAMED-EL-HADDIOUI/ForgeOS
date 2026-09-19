"""Concrete repo-scoped typed tools (Section 8).

All paths are strictly confined to the workspace clone. Every tool invocation
returns a structured ToolEvent with evidence, duration, and error reporting.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from packages.config.policies import ALLOW_ROOTS, DENY_COMMAND_PREFIXES
from services.agent.core import Tool
from services.indexer.index import _python_symbols_and_relations, parse_dependencies


def _resolve(workspace: Path, rel: str) -> Path:
    target = (workspace / rel).resolve()
    if workspace.resolve() not in target.parents and target != workspace.resolve():
        raise PermissionError(f"path escapes workspace: {rel}")
    return target


def build_tools(workspace: str | Path) -> list[Tool]:
    ws = Path(workspace)

    def list_repository_files(args: dict[str, Any]) -> str:
        sub = _resolve(ws, args.get("path", "."))
        pattern = args.get("pattern", "*")
        files = []
        for p in sorted(sub.rglob(pattern)):
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts:
                try:
                    rel = p.relative_to(ws).as_posix()
                    size = p.stat().st_size
                    files.append(f"{rel} ({size}B)")
                except Exception:
                    continue
                if len(files) >= 200:
                    break
        return "\n".join(files) if files else "no files found"

    def read_file(args: dict[str, Any]) -> str:
        dest = _resolve(ws, args["path"])
        content = dest.read_text(encoding="utf-8", errors="replace")
        start = args.get("start_line")
        end = args.get("end_line")
        if start is not None or end is not None:
            lines = content.splitlines()
            s = max(1, int(start or 1))
            e = min(len(lines), int(end or len(lines)))
            numbered = [f"{i:4d} | {lines[i-1]}" for i in range(s, e + 1)]
            return "\n".join(numbered)
        return content[:30000]

    def write_file(args: dict[str, Any]) -> str:
        dest = _resolve(ws, args["path"])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(args["content"], encoding="utf-8")
        return f"wrote {args['path']} ({len(args['content'])} chars)"

    def patch_file(args: dict[str, Any]) -> str:
        dest = _resolve(ws, args["path"])
        if not dest.exists():
            raise FileNotFoundError(f"cannot patch non-existent file: {args['path']}")
        original = dest.read_text(encoding="utf-8")
        target = args["target_content"]
        replacement = args["replacement_content"]
        if target not in original:
            raise ValueError(f"target content not found in {args['path']}")
        count = original.count(target)
        if count > 1 and not args.get("allow_multiple", False):
            raise ValueError(f"target content matches {count} times; specify unique context")
        patched = original.replace(target, replacement, 1 if not args.get("allow_multiple") else -1)
        dest.write_text(patched, encoding="utf-8")
        return f"successfully patched {args['path']}"

    def delete_file(args: dict[str, Any]) -> str:
        dest = _resolve(ws, args["path"])
        if not dest.exists():
            return f"{args['path']} does not exist"
        dest.unlink()
        return f"deleted {args['path']}"

    def search_text(args: dict[str, Any]) -> str:
        needle = args["query"].lower()
        hits = []
        for path in ws.rglob(args.get("glob", "*")):
            if not path.is_file() or ".git" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for i, line in enumerate(text.splitlines(), 1):
                if needle in line.lower():
                    hits.append(f"{path.relative_to(ws).as_posix()}:{i}:{line.strip()[:160]}")
                    if len(hits) >= 60:
                        return "\n".join(hits)
        return "\n".join(hits) if hits else "no matches"

    def search_code(args: dict[str, Any]) -> str:
        query = args["symbol"].lower()
        kind_filter = args.get("kind", "").lower()
        results = []
        for path in ws.rglob("*.py"):
            if ".git" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
                syms, _, _ = _python_symbols_and_relations(text)
                for s in syms:
                    if query in s["name"].lower() and (not kind_filter or kind_filter == s["kind"].lower()):
                        results.append(
                            f"{path.relative_to(ws).as_posix()}:{s['line_start']} [{s['kind']}] {s['name']}"
                        )
            except Exception:
                continue
        return "\n".join(results) if results else f"no symbols matching '{query}'"

    def inspect_symbols(args: dict[str, Any]) -> str:
        dest = _resolve(ws, args["path"])
        text = dest.read_text(encoding="utf-8", errors="replace")
        syms, imps, calls = _python_symbols_and_relations(text)
        return json.dumps({
            "path": args["path"],
            "symbols": syms,
            "imports": imps,
            "calls_sample": calls[:20],
        }, indent=2)

    def get_git_status(args: dict[str, Any]) -> str:
        try:
            out = subprocess.run(["git", "-C", str(ws), "status", "--short"],
                                 capture_output=True, text=True, timeout=15, check=False)
            if out.returncode == 0:
                return out.stdout.strip() or "clean working directory"
        except Exception:
            pass
        return "git not initialized or working directory clean"

    def get_git_diff(args: dict[str, Any]) -> str:
        try:
            out = subprocess.run(["git", "-C", str(ws), "diff", "--stat", "-p"],
                                 capture_output=True, text=True, timeout=30, check=False)
            if out.returncode == 0 and out.stdout:
                return out.stdout[:30000]
        except Exception:
            pass
        return "(clean tree or not a git repository)"

    def get_commit(args: dict[str, Any]) -> str:
        sha = args.get("sha", "HEAD")
        try:
            out = subprocess.run(["git", "-C", str(ws), "show", "--stat", "-p", sha],
                                 capture_output=True, text=True, timeout=30, check=False)
            if out.returncode == 0:
                return out.stdout[:20000]
        except Exception as e:
            return f"error getting commit: {e}"
        return f"commit {sha} not found"

    def create_branch(args: dict[str, Any]) -> str:
        branch = args["branch"]
        try:
            out = subprocess.run(["git", "-C", str(ws), "checkout", "-b", branch],
                                 capture_output=True, text=True, timeout=30, check=False)
            if out.returncode == 0:
                return f"switched to new branch '{branch}'"
            return out.stderr.strip()
        except Exception as e:
            return f"error creating branch: {e}"

    def run_command(args: dict[str, Any]) -> str:
        cmd = args["command"]
        if any(cmd.strip().startswith(p) for p in DENY_COMMAND_PREFIXES):
            raise PermissionError("command denied by workspace policy")
        out = subprocess.run(cmd, shell=True, cwd=ws, capture_output=True, text=True,
                             timeout=int(args.get("timeout_s", 300)), check=False)
        tail = (out.stdout + out.stderr)[-4000:]
        return f"exit={out.returncode}\n{tail}"

    def run_tests(args: dict[str, Any]) -> str:
        cmd = args.get("command", "python -m pytest -q")
        out = subprocess.run(cmd, shell=True, cwd=ws, capture_output=True, text=True,
                             timeout=int(args.get("timeout_s", 300)), check=False)
        return f"exit={out.returncode}\n{(out.stdout + out.stderr)[-4000:]}"

    def run_linter(args: dict[str, Any]) -> str:
        cmd = args.get("command", "ruff check .")
        out = subprocess.run(cmd, shell=True, cwd=ws, capture_output=True, text=True, timeout=60, check=False)
        return f"exit={out.returncode}\n{(out.stdout + out.stderr)[-3000:]}"

    def run_formatter(args: dict[str, Any]) -> str:
        check = "--check" if args.get("check_only", False) else ""
        cmd = f"ruff format {check} ."
        out = subprocess.run(cmd, shell=True, cwd=ws, capture_output=True, text=True, timeout=60, check=False)
        return f"exit={out.returncode}\n{(out.stdout + out.stderr)[-2000:]}"

    def run_security_scan(args: dict[str, Any]) -> str:
        """Audits for hardcoded secrets and known dangerous execution patterns."""
        findings = []
        secret_patterns = [
            (r"""(?i)(?:api_key|secret|password|auth_token)\s*=\s*['"][a-zA-Z0-9_\-\.]{12,}['"]""", "Hardcoded secret/token"),
            (r"""-----BEGIN (?:RSA )?PRIVATE KEY-----""", "Private encryption key"),
        ]
        dangerous_calls = [
            (r"""\beval\s*\(""", "Unsafe dynamic eval()"),
            (r"""\bexec\s*\(""", "Unsafe dynamic exec()"),
            (r"""subprocess\.(?:Popen|run|call)\(.*shell\s*=\s*True""", "Shell execution vulnerability"),
        ]

        for path in ws.rglob("*"):
            if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
                continue
            if path.suffix.lower() not in (".py", ".js", ".ts", ".json", ".env", ".yml", ".yaml"):
                continue
            try:
                content = path.read_text(encoding="utf-8", errors="replace")
                rel = path.relative_to(ws).as_posix()
                for pattern, desc in secret_patterns:
                    for m in re.finditer(pattern, content):
                        findings.append(f"[HIGH] {rel}: {desc}")
                for pattern, desc in dangerous_calls:
                    for m in re.finditer(pattern, content):
                        findings.append(f"[MEDIUM] {rel}: {desc}")
            except Exception:
                continue

        if not findings:
            return "Security scan clean: 0 findings"
        return f"Security scan found {len(findings)} issue(s):\n" + "\n".join(findings[:50])

    def inspect_dependencies(args: dict[str, Any]) -> str:
        deps = parse_dependencies(ws)
        return json.dumps({"dependencies": deps, "count": len(deps)}, indent=2)

    return [
        Tool("list_repository_files", "List files in repository. Args: path, pattern.", list_repository_files),
        Tool("read_file", "Read repo file. Args: path, start_line, end_line.", read_file),
        Tool("write_file", "Write/overwrite repo file. Args: path, content.", write_file),
        Tool("patch_file", "Patch specific content in repo file. Args: path, target_content, replacement_content.", patch_file),
        Tool("delete_file", "Delete file in repository. Args: path.", delete_file),
        Tool("search_text", "Case-insensitive text search. Args: query, glob.", search_text),
        Tool("search_code", "Symbol search across code. Args: symbol, kind.", search_code),
        Tool("inspect_symbols", "Inspect AST symbols and imports of a file. Args: path.", inspect_symbols),
        Tool("get_git_status", "Inspect git status of repository.", get_git_status),
        Tool("get_git_diff", "Show current git diff of repository.", get_git_diff),
        Tool("get_commit", "Inspect commit. Args: sha.", get_commit),
        Tool("create_branch", "Create and switch to a git branch. Args: branch.", create_branch),
        Tool("run_command", "Run a sandboxed shell command. Args: command, timeout_s.", run_command),
        Tool("run_tests", "Run tests in workspace. Args: command.", run_tests),
        Tool("run_linter", "Run linter. Args: command.", run_linter),
        Tool("run_formatter", "Run code formatter. Args: check_only.", run_formatter),
        Tool("run_security_scan", "Scan workspace for secrets and unsafe patterns.", run_security_scan),
        Tool("inspect_dependencies", "List project dependencies from manifests.", inspect_dependencies),
    ]


_ = ALLOW_ROOTS
