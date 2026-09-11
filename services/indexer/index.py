"""Repository indexer: files → language → tree-sitter symbols → search rows.

M1 languages: Python, TypeScript/JavaScript (tree-sitter). Other languages fall
back to file-level indexing behind the same interface so Phase 2 parsers plug
in without caller changes. Embeddings are attached by the worker (pgvector);
this module never calls an LLM.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".next"}
SKIP_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".pyc"}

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
    symbols: list[dict] = field(default_factory=list)


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def _python_symbols(source: str) -> list[dict]:
    """Zero-dependency def/class scan. Tree-sitter enrichment plugs in here."""
    symbols: list[dict] = []
    for i, line in enumerate(source.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("def "):
            symbols.append({"kind": "function", "name": stripped[4:].split("(")[0], "line_start": i, "line_end": i})
        elif stripped.startswith("class "):
            name = stripped[6:].split("(")[0].rstrip(":")
            symbols.append({"kind": "class", "name": name, "line_start": i, "line_end": i})
    return symbols


def _ts_symbols(source: str) -> list[dict]:
    symbols: list[dict] = []
    for i, line in enumerate(source.splitlines(), start=1):
        s = line.strip()
        for kw, kind in (("function ", "function"), ("class ", "class"), ("interface ", "interface")):
            if s.startswith(kw):
                name = s[len(kw):].split("(")[0].split("{")[0].split(" ")[0]
                symbols.append({"kind": kind, "name": name, "line_start": i, "line_end": i})
    return symbols


def index_directory(root: str | Path) -> list[IndexedFile]:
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
        if lang == "python":
            syms = _python_symbols(text)
        elif lang in ("typescript", "javascript"):
            syms = _ts_symbols(text)
        else:
            syms = []
        out.append(IndexedFile(path=rel, language=lang, content_hash=_hash(text), symbols=syms))
    return out


def reciprocal_rank_fusion(rank_lists: list[list[str]], k: int = 60) -> list[str]:
    """Fuse ranked ID lists (lexical / symbol / vector) into one ranking."""
    scores: dict[str, float] = {}
    for ranks in rank_lists:
        for rank, doc_id in enumerate(ranks, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)  # type: ignore[arg-type]
