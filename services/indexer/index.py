"""Repository indexer & code intelligence engine (Sections 10 & 11).

Extracts files, symbols, imports, calls, and dependencies across Python,
TypeScript/JavaScript, Go, Rust, and Java. Builds a repository knowledge graph
and provides React Flow compatible exports for the architecture visualization.
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next", ".pytest_cache"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".pyc", ".tar", ".gz"}

LANGUAGE_BY_SUFFIX = {
    ".py": "python",
    ".ts": "typescript", ".tsx": "typescript",
    ".js": "javascript", ".jsx": "javascript",
    ".java": "java", ".go": "go", ".rs": "rust",
}


@dataclass
class IndexedFile:
    path: str
    language: str
    content_hash: str
    symbols: list[dict[str, Any]] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    calls: list[str] = field(default_factory=list)


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def _python_symbols_and_relations(source: str) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    """AST-driven symbol and relation extraction for Python with graceful syntax error fallback."""
    symbols: list[dict[str, Any]] = []
    imports: list[str] = []
    calls: list[str] = []

    try:
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                for alias in node.names:
                    imports.append(f"{mod}.{alias.name}" if mod else alias.name)
            elif isinstance(node, ast.ClassDef):
                bases = [b.id for b in node.bases if isinstance(b, ast.Name)]
                symbols.append({
                    "kind": "class",
                    "name": node.name,
                    "line_start": node.lineno,
                    "line_end": getattr(node, "end_lineno", node.lineno),
                    "bases": bases,
                    "doc": ast.get_docstring(node) or "",
                })
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                # Detect endpoint decorators (e.g. @app.get, @router.post)
                decorators = []
                for dec in node.decorator_list:
                    if isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
                        decorators.append(dec.func.attr)
                    elif isinstance(dec, ast.Attribute):
                        decorators.append(dec.attr)
                    elif isinstance(dec, ast.Name):
                        decorators.append(dec.id)
                kind = "endpoint" if any(d in ("get", "post", "put", "delete", "patch") for d in decorators) else "function"
                symbols.append({
                    "kind": kind,
                    "name": node.name,
                    "line_start": node.lineno,
                    "line_end": getattr(node, "end_lineno", node.lineno),
                    "args": [a.arg for a in node.args.args],
                    "doc": ast.get_docstring(node) or "",
                })
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    calls.append(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    calls.append(node.func.attr)
        return symbols, list(set(imports)), list(set(calls))
    except Exception:
        # Fallback to line scanner on parse errors
        return _fallback_python_symbols(source), [], []


def _fallback_python_symbols(source: str) -> list[dict[str, Any]]:
    symbols: list[dict[str, Any]] = []
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("def "):
            name = stripped[4:].split("(")[0].strip()
            symbols.append({"kind": "function", "name": name, "line_start": i, "line_end": i})
        elif stripped.startswith("class "):
            name = stripped[6:].split("(")[0].rstrip(":").strip()
            symbols.append({"kind": "class", "name": name, "line_start": i, "line_end": i})
    return symbols


def _ts_symbols_and_relations(source: str) -> tuple[list[dict[str, Any]], list[str], list[str]]:
    symbols: list[dict[str, Any]] = []
    imports: list[str] = []
    calls: list[str] = []

    for i, line in enumerate(source.splitlines(), start=1):
        s = line.strip()
        # Imports: import ... from '...' or require('...')
        imp_match = re.search(r"""(?:import\s+.*?from\s+['"]([^'"]+)['"]|require\(['"]([^'"]+)['"]\))""", s)
        if imp_match:
            imports.append(imp_match.group(1) or imp_match.group(2))

        # Match (export)? (class|interface|function|type) <name>
        sym_match = re.search(r"""(?:export\s+)?(?:default\s+)?(class|interface|function|type)\s+([a-zA-Z0-9_$]+)""", s)
        if sym_match:
            kind = sym_match.group(1)
            name = sym_match.group(2)
            symbols.append({"kind": kind, "name": name, "line_start": i, "line_end": i})
        elif s.startswith(("export const ", "const ")):
            const_match = re.search(r"""(?:export\s+)?const\s+([a-zA-Z0-9_$]+)\s*=""", s)
            if const_match:
                symbols.append({"kind": "constant", "name": const_match.group(1), "line_start": i, "line_end": i})

        # Basic calls
        call_match = re.findall(r"\b([a-zA-Z_$][a-zA-Z0-9_$]*)\s*\(", s)
        for c in call_match:
            if c not in ("if", "for", "while", "switch", "catch", "function"):
                calls.append(c)

    return symbols, list(set(imports)), list(set(calls[:50]))


def _go_symbols(source: str) -> tuple[list[dict[str, Any]], list[str]]:
    symbols: list[dict[str, Any]] = []
    imports: list[str] = []
    for i, line in enumerate(source.splitlines(), start=1):
        s = line.strip()
        if s.startswith("import "):
            m = re.findall(r'"([^"]+)"', s)
            imports.extend(m)
        if s.startswith("func "):
            name = s[5:].split("(")[0].strip()
            symbols.append({"kind": "function", "name": name, "line_start": i, "line_end": i})
        elif s.startswith("type ") and " struct" in s:
            name = s[5:].split()[0].strip()
            symbols.append({"kind": "struct", "name": name, "line_start": i, "line_end": i})
        elif s.startswith("type ") and " interface" in s:
            name = s[5:].split()[0].strip()
            symbols.append({"kind": "interface", "name": name, "line_start": i, "line_end": i})
    return symbols, list(set(imports))


def _rust_symbols(source: str) -> tuple[list[dict[str, Any]], list[str]]:
    symbols: list[dict[str, Any]] = []
    imports: list[str] = []
    for i, line in enumerate(source.splitlines(), start=1):
        s = line.strip()
        if s.startswith("use "):
            imports.append(s[4:].rstrip(";").strip())
        if "fn " in s:
            parts = s.split("fn ", 1)
            name = parts[1].split("(")[0].strip()
            symbols.append({"kind": "function", "name": name, "line_start": i, "line_end": i})
        elif s.startswith(("struct ", "pub struct ")):
            name = s.split("struct ", 1)[1].split("{")[0].split("(")[0].strip()
            symbols.append({"kind": "struct", "name": name, "line_start": i, "line_end": i})
        elif s.startswith(("enum ", "pub enum ")):
            name = s.split("enum ", 1)[1].split("{")[0].strip()
            symbols.append({"kind": "enum", "name": name, "line_start": i, "line_end": i})
    return symbols, list(set(imports))


def parse_dependencies(root: str | Path) -> list[dict[str, Any]]:
    """Inspects manifest files to identify project dependencies and ecosystems."""
    root = Path(root)
    deps: list[dict[str, Any]] = []

    # Python: requirements.txt
    req_file = root / "requirements.txt"
    if req_file.exists():
        try:
            for line in req_file.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip().split("#")[0]
                if line and not line.startswith("-"):
                    parts = re.split(r"[><=~]=", line, maxsplit=1)
                    name = parts[0].strip()
                    version = parts[1].strip() if len(parts) > 1 else "*"
                    deps.append({"name": name, "version": version, "ecosystem": "pypi", "is_dev": False})
        except Exception:
            pass

    # Node: package.json
    pkg_file = root / "package.json"
    if pkg_file.exists():
        try:
            data = json.loads(pkg_file.read_text(encoding="utf-8", errors="replace"))
            for name, ver in data.get("dependencies", {}).items():
                deps.append({"name": name, "version": ver, "ecosystem": "npm", "is_dev": False})
            for name, ver in data.get("devDependencies", {}).items():
                deps.append({"name": name, "version": ver, "ecosystem": "npm", "is_dev": True})
        except Exception:
            pass

    # Rust: Cargo.toml
    cargo_file = root / "Cargo.toml"
    if cargo_file.exists():
        try:
            text = cargo_file.read_text(encoding="utf-8", errors="replace")
            in_deps = False
            for line in text.splitlines():
                s = line.strip()
                if s == "[dependencies]":
                    in_deps = True
                    continue
                elif s.startswith("[") and s.endswith("]"):
                    in_deps = False
                elif in_deps and "=" in s:
                    name, ver = s.split("=", 1)
                    deps.append({"name": name.strip(), "version": ver.strip().strip('"'), "ecosystem": "cargo", "is_dev": False})
        except Exception:
            pass

    return deps


def index_directory(root: str | Path) -> list[IndexedFile]:
    """Indexes files, extracting symbols, imports, and cross-file relations."""
    root = Path(root)
    out: list[IndexedFile] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in SKIP_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = path.relative_to(root).as_posix()
        lang = LANGUAGE_BY_SUFFIX.get(path.suffix.lower(), "unknown")

        syms: list[dict[str, Any]] = []
        imports: list[str] = []
        calls: list[str] = []

        if lang == "python":
            syms, imports, calls = _python_symbols_and_relations(text)
        elif lang in ("typescript", "javascript"):
            syms, imports, calls = _ts_symbols_and_relations(text)
        elif lang == "go":
            syms, imports = _go_symbols(text)
        elif lang == "rust":
            syms, imports = _rust_symbols(text)

        out.append(IndexedFile(
            path=rel,
            language=lang,
            content_hash=_hash(text),
            symbols=syms,
            imports=imports,
            calls=calls,
        ))
    return out


@dataclass
class KnowledgeGraph:
    nodes: list[dict[str, Any]] = field(default_factory=list)
    edges: list[dict[str, Any]] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    entrypoints: list[str] = field(default_factory=list)
    test_suites: list[str] = field(default_factory=list)

    def to_react_flow(self) -> dict[str, list[dict[str, Any]]]:
        """Formats graph for direct rendering in React Flow."""
        rf_nodes = []
        row = 0
        for i, n in enumerate(self.nodes):
            rf_nodes.append({
                "id": n["id"],
                "type": "default" if n["type"] != "entrypoint" else "input",
                "data": {"label": f"{n['name']} ({n['type']})"},
                "position": {"x": (i % 4) * 220, "y": row * 90},
            })
            if (i + 1) % 4 == 0:
                row += 1

        rf_edges = []
        for i, e in enumerate(self.edges):
            rf_edges.append({
                "id": f"edge-{i}",
                "source": e["source"],
                "target": e["target"],
                "label": e.get("relation", "uses"),
                "animated": e.get("relation") in ("calls", "imports"),
            })

        return {"nodes": rf_nodes, "edges": rf_edges}


def build_knowledge_graph(root: str | Path) -> KnowledgeGraph:
    """Constructs the repository knowledge graph (Section 11) from indexed files and manifest data."""
    root = Path(root)
    files = index_directory(root)
    deps = parse_dependencies(root)

    graph = KnowledgeGraph()
    frameworks = set()
    entrypoints = []
    test_suites = []

    # Map file path to node id
    file_node_map: dict[str, str] = {}

    for f in files:
        f_id = f"file:{f.path}"
        file_node_map[f.path] = f_id

        is_entry = any(f.path.endswith(e) for e in ("main.py", "app.py", "index.ts", "index.js", "main.go", "main.rs"))
        is_test = "test" in f.path.lower() or f.path.startswith("tests/")

        if is_entry:
            entrypoints.append(f.path)
        if is_test:
            test_suites.append(f.path)

        graph.nodes.append({
            "id": f_id,
            "name": f.path,
            "type": "entrypoint" if is_entry else ("test" if is_test else "file"),
            "language": f.language,
        })

        # Add symbols as child nodes with 'contains' edge
        for s in f.symbols:
            s_id = f"sym:{f.path}:{s['name']}"
            graph.nodes.append({
                "id": s_id,
                "name": s["name"],
                "type": s["kind"],
                "file": f.path,
            })
            graph.edges.append({
                "source": f_id,
                "target": s_id,
                "relation": "contains",
            })

        # Detect frameworks by imports or files
        for imp in f.imports:
            imp_lower = imp.lower()
            if "fastapi" in imp_lower:
                frameworks.add("FastAPI")
            elif "flask" in imp_lower:
                frameworks.add("Flask")
            elif "django" in imp_lower:
                frameworks.add("Django")
            elif "next" in imp_lower or "react" in imp_lower:
                frameworks.add("Next.js/React")
            elif "celery" in imp_lower:
                frameworks.add("Celery")
            elif "sqlalchemy" in imp_lower:
                frameworks.add("SQLAlchemy")
            elif "pytest" in imp_lower:
                frameworks.add("pytest")

    # Add dependency nodes
    for d in deps:
        d_id = f"dep:{d['name']}"
        graph.nodes.append({
            "id": d_id,
            "name": d["name"],
            "type": "dependency",
            "version": d["version"],
            "ecosystem": d["ecosystem"],
        })

    graph.frameworks = sorted(frameworks)
    graph.entrypoints = sorted(entrypoints)
    graph.test_suites = sorted(test_suites)
    return graph


def reciprocal_rank_fusion(rank_lists: list[list[str]], k: int = 60) -> list[str]:
    """Fuse ranked ID lists (lexical / symbol / vector) into one ranking."""
    scores: dict[str, float] = {}
    for ranks in rank_lists:
        for rank, doc_id in enumerate(ranks, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)  # type: ignore[arg-type]
