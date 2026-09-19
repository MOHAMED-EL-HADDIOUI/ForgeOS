"""Unit tests for Code Intelligence & Knowledge Graph (Sections 10 & 11)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from services.indexer.index import (
    _python_symbols_and_relations,
    _ts_symbols_and_relations,
    build_knowledge_graph,
    parse_dependencies,
)


def test_python_ast_extracts_symbols_and_endpoints():
    code = """
import os
from fastapi import FastAPI

app = FastAPI()

class OrderService:
    def __init__(self, db):
        self.db = db

@app.get("/orders/{order_id}")
def get_order(order_id: int):
    return {"id": order_id}

def calculate_discount(price, pct):
    if pct == 100:
        return 0.0
    return price * (1.0 - pct / 100.0)
"""
    symbols, imports, calls = _python_symbols_and_relations(code)
    names = {s["name"]: s["kind"] for s in symbols}
    assert "OrderService" in names
    assert names["OrderService"] == "class"
    assert "get_order" in names
    assert names["get_order"] == "endpoint"
    assert "calculate_discount" in names
    assert names["calculate_discount"] == "function"

    assert "os" in imports
    assert "fastapi.FastAPI" in imports

    assert "FastAPI" in calls

def test_typescript_symbol_extraction():
    ts_code = """
import { useState } from 'react';

export interface User {
    id: string;
    name: string;
}

export class UserService {
    getUser() { return null; }
}

export const helper = () => {};
"""
    symbols, imports, _ = _ts_symbols_and_relations(ts_code)
    names = {s["name"]: s["kind"] for s in symbols}

    assert "User" in names
    assert names["User"] == "interface"
    assert "UserService" in names
    assert names["UserService"] == "class"
    assert "react" in imports


def test_dependency_manifest_parsing(tmp_path):
    req = tmp_path / "requirements.txt"
    req.write_text("fastapi==0.110.0\npydantic>=2.0\npytest\n", encoding="utf-8")

    pkg = tmp_path / "package.json"
    pkg.write_text('{"dependencies": {"react": "^19.0.0"}, "devDependencies": {"typescript": "^5.0.0"}}', encoding="utf-8")

    deps = parse_dependencies(tmp_path)
    dep_map = {d["name"]: d for d in deps}

    assert "fastapi" in dep_map
    assert dep_map["fastapi"]["ecosystem"] == "pypi"
    assert "react" in dep_map
    assert dep_map["react"]["ecosystem"] == "npm"
    assert dep_map["typescript"]["is_dev"] is True


def test_knowledge_graph_react_flow_export(tmp_path):
    src = tmp_path / "main.py"
    src.write_text("from fastapi import FastAPI\napp = FastAPI()\n\ndef run():\n    pass\n", encoding="utf-8")

    kg = build_knowledge_graph(tmp_path)
    assert "FastAPI" in kg.frameworks
    assert "main.py" in kg.entrypoints

    rf = kg.to_react_flow()
    assert "nodes" in rf and "edges" in rf
    assert len(rf["nodes"]) >= 2
    assert any(n["type"] == "input" for n in rf["nodes"])
