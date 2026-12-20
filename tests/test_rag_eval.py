"""Golden set RAG : schema du fichier et calcul des metriques calibration/holdout."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_eval():
    spec = importlib.util.spec_from_file_location("eval_rag", ROOT / "scripts" / "eval_rag.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_rag_golden_fichier_schema_et_holdout():
    path = ROOT / "tests" / "fixtures" / "rag_golden.json"
    assert path.is_file(), "tests/fixtures/rag_golden.json manquant"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    assert 30 <= len(data) <= 50, len(data)
    ids = [case["id"] for case in data]
    assert len(ids) == len(set(ids))
    held = [case for case in data if case["holdout"]]
    ratio = len(held) / len(data)
    assert 0.25 <= ratio <= 0.35, ratio
    for case in data:
        assert set(case) == {
            "id", "query", "expected_paths", "expected_none", "category", "holdout"
        }, case.get("id")
        assert isinstance(case["query"], str) and case["query"].strip()
        assert isinstance(case["category"], str) and case["category"].strip()
        assert isinstance(case["holdout"], bool)
        assert isinstance(case["expected_none"], bool)
        assert isinstance(case["expected_paths"], list)
        if case["expected_none"]:
            assert case["expected_paths"] == [], case["id"]
        else:
            assert case["expected_paths"], case["id"]
            assert all(isinstance(p, str) and p.endswith(".md") for p in case["expected_paths"])
    categories = {case["category"] for case in data}
    assert len(categories) >= 8, categories


def test_evaluate_golden_separe_calibration_holdout_et_compte_qualite():
    mod = _load_eval()
    cases = [
        {"id": "c1", "query": "q1", "expected_paths": ["demo/a.md"],
         "expected_none": False, "category": "x", "holdout": False},
        {"id": "c2", "query": "q2", "expected_paths": [],
         "expected_none": True, "category": "x", "holdout": False},
        {"id": "c3", "query": "q3", "expected_paths": ["demo/b.md"],
         "expected_none": False, "category": "x", "holdout": True},
        {"id": "c4", "query": "q4", "expected_paths": [],
         "expected_none": True, "category": "x", "holdout": True},
    ]

    def fake_search(query, limit=5):
        if query == "q1":
            return {"covered": True, "quality": True, "hits": [{"path": "demo/a.md"}]}
        if query == "q2":
            return {"covered": False, "quality": False, "hits": []}
        if query == "q3":
            return {"covered": True, "quality": False, "hits": [{"path": "demo/other.md"}]}
        return {"covered": True, "quality": True, "hits": [{"path": "_subjects/x.md"}]}

    report = mod.evaluate_golden(
        cases, fake_search, limit=5,
        identity={"indexRunId": 7, "indexHash": "h", "scoringVersion": "s"},
    )
    assert report["indexRunId"] == 7
    assert report["indexHash"] == "h"
    assert report["scoringVersion"] == "s"
    summary = report["summary"]
    assert summary["positive_count"] == 2
    assert summary["negative_count"] == 2
    assert summary["recall_at"]["1"] == 0.5
    assert summary["recall_at"]["3"] == 0.5
    assert summary["recall_at"]["5"] == 0.5
    assert summary["quality_false_negative"] == 1
    assert summary["quality_false_positive"] == 1
    cal = report["groups"]["calibration"]
    hold = report["groups"]["holdout"]
    assert cal["recall_at"]["3"] == 1.0
    assert cal["quality_false_positive"] == 0
    assert hold["recall_at"]["3"] == 0.0
    assert hold["quality_false_positive"] == 1
    by_id = {row["id"]: row for row in report["cases"]}
    assert by_id["c1"]["hit_rank"] == 1
    assert by_id["c3"]["hit_rank"] is None
