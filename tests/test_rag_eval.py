"""Golden set RAG : schema du fichier, groupes et controle des negatifs."""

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


def test_rag_golden_fichier_schema_et_groupes():
    path = ROOT / "tests" / "fixtures" / "rag_golden.json"
    assert path.is_file(), "tests/fixtures/rag_golden.json manquant"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, list)
    assert len(data) == 64, len(data)
    ids = [case["id"] for case in data]
    assert len(ids) == len(set(ids))
    held = [case for case in data if case["holdout"]]
    volatile = [case for case in data if case["volatile"]]
    assert len(held) == 0, len(held)
    assert len(volatile) == 4, len(volatile)
    for case in data:
        assert set(case) == {
            "id", "query", "expected_paths", "expected_none", "category",
            "holdout", "volatile",
        }, case.get("id")
        assert isinstance(case["query"], str) and case["query"].strip()
        assert isinstance(case["category"], str) and case["category"].strip()
        assert isinstance(case["holdout"], bool)
        assert isinstance(case["volatile"], bool)
        assert isinstance(case["expected_none"], bool)
        assert isinstance(case["expected_paths"], list)
        if case["expected_none"]:
            assert case["expected_paths"] == [], case["id"]
        else:
            assert case["expected_paths"], case["id"]
            assert all(isinstance(p, str) and p.endswith(".md") for p in case["expected_paths"])
    categories = {case["category"] for case in data}
    assert len(categories) >= 9, categories
    assert len([c for c in data if c["expected_none"]]) >= 10


def test_evaluate_golden_groupes_volatile_et_invalid_exclus():
    mod = _load_eval()
    cases = [
        {"id": "c1", "query": "q1", "expected_paths": ["demo/a.md"],
         "expected_none": False, "category": "x", "holdout": False, "volatile": False},
        {"id": "c2", "query": "q2", "expected_paths": [],
         "expected_none": True, "category": "x", "holdout": False, "volatile": False},
        {"id": "c3", "query": "q3", "expected_paths": ["demo/b.md"],
         "expected_none": False, "category": "x", "holdout": True, "volatile": False},
        {"id": "c4", "query": "q4", "expected_paths": [],
         "expected_none": True, "category": "x", "holdout": True, "volatile": False},
        {"id": "c5", "query": "q5", "expected_paths": ["demo/c.md"],
         "expected_none": False, "category": "x", "holdout": False, "volatile": True},
        {"id": "c6", "query": "q6", "expected_paths": [],
         "expected_none": True, "category": "x", "holdout": False, "volatile": False},
    ]

    def fake_search(query, limit=5):
        if query == "q1":
            return {"covered": True, "quality": True, "hits": [{"path": "demo/a.md"}]}
        if query == "q2":
            return {"covered": False, "quality": False, "hits": []}
        if query == "q3":
            return {"covered": True, "quality": False, "hits": [{"path": "demo/other.md"}]}
        if query == "q4":
            return {"covered": True, "quality": True, "hits": [{"path": "_subjects/x.md"}]}
        if query == "q5":
            return {"covered": True, "quality": True, "hits": [{"path": "demo/c.md"}]}
        return {"covered": True, "quality": True, "hits": [{"path": "demo/z.md"}]}

    phrase_hits = {"q2": 0, "q4": 0, "q6": 2}
    report = mod.evaluate_golden(
        cases, fake_search, limit=5,
        identity={"indexRunId": 7, "indexHash": "h", "scoringVersion": "s"},
        phrase_hit_fn=lambda query: phrase_hits[query],
    )
    assert report["indexRunId"] == 7
    assert report["indexHash"] == "h"
    assert report["scoringVersion"] == "s"
    assert [item["id"] for item in report["invalid"]] == ["c6"]
    by_id = {row["id"]: row for row in report["cases"]}
    assert by_id["c6"]["invalid"] is True
    assert by_id["c2"]["invalid"] is False
    summary = report["summary"]
    assert summary["invalid_count"] == 1
    assert summary["positive_count"] == 3
    assert summary["negative_count"] == 2
    assert summary["recall_at"]["1"] == 0.6667
    assert summary["recall_at"]["3"] == 0.6667
    assert summary["recall_at"]["5"] == 0.6667
    assert summary["quality_false_negative"] == 1
    assert summary["quality_false_positive"] == 1
    assert summary["quality_on_miss"] == 0
    assert "latency_ms_p50" in summary and "latency_ms_p95" in summary
    cal = report["groups"]["calibration"]
    hold = report["groups"]["holdout"]
    vol = report["groups"]["volatile"]
    assert cal["count"] == 2
    assert cal["recall_at"]["3"] == 1.0
    assert cal["quality_false_positive"] == 0
    assert cal["quality_false_negative"] == 0
    assert hold["count"] == 2
    assert hold["recall_at"]["3"] == 0.0
    assert hold["quality_false_positive"] == 1
    assert vol["count"] == 1
    assert vol["recall_at"]["1"] == 1.0
    assert by_id["c1"]["hit_rank"] == 1
    assert by_id["c3"]["hit_rank"] is None


def test_evaluate_golden_warm_up_non_chronometre(monkeypatch):
    mod = _load_eval()
    cases = [
        {"id": "c1", "query": "q1", "expected_paths": ["a.md"],
         "expected_none": False, "category": "x", "holdout": False, "volatile": False},
    ]
    calls: list[str] = []

    def fake_search(query, limit=5):
        calls.append(query)
        return {"covered": True, "quality": True, "hits": [{"path": "a.md"}]}

    ticks = iter([10.0, 10.5])
    def fake_perf_counter():
        try:
            return next(ticks)
        except StopIteration as exc:
            raise AssertionError("perf_counter appele pendant le warm-up") from exc

    monkeypatch.setattr(mod.time, "perf_counter", fake_perf_counter)
    report = mod.evaluate_golden(
        cases, fake_search, limit=5, warm_up=True, phrase_hit_fn=lambda query: 0,
    )
    assert len(calls) == 2
    assert calls[0] != "q1"
    assert calls[1] == "q1"
    assert report["cases"][0]["latency_ms"] == 500.0
    assert report["summary"]["latency_ms_p50"] == 500.0


def test_evaluate_golden_exclut_holdout_avant_recherche():
    mod = _load_eval()
    cases = [
        {"id": "c1", "query": "cal", "expected_paths": ["a.md"],
         "expected_none": False, "category": "x", "holdout": False, "volatile": False},
        {"id": "h1", "query": "holdout-secret", "expected_paths": ["b.md"],
         "expected_none": False, "category": "x", "holdout": True, "volatile": False},
    ]
    called: list[str] = []

    def fake_search(query, limit=5):
        called.append(query)
        return {"covered": True, "quality": True, "hits": [{"path": "a.md"}]}

    report = mod.evaluate_golden(
        cases, fake_search, limit=5, exclude_holdout=True,
        phrase_hit_fn=lambda query: 0,
    )
    assert called == ["cal"]
    assert report["groups"]["holdout"]["count"] == 0
    assert report["groups"]["calibration"]["count"] == 1
    assert [row["id"] for row in report["cases"]] == ["c1"]


def test_holdout_v4_refuse_si_sha256_diverge(tmp_path):
    import hashlib

    mod = _load_eval()
    golden = tmp_path / "holdout-v4.json"
    golden.write_text('{"questions": []}', encoding="utf-8")
    sidecar = tmp_path / "holdout-v4.sha256"
    sidecar.write_text(
        hashlib.sha256(golden.read_bytes()).hexdigest() + "  holdout-v4.json\n",
        encoding="utf-8",
    )
    assert mod.load_cases(golden) == []
    golden.write_text('{"questions": [{"id": "x"}]}', encoding="utf-8")
    try:
        mod.load_cases(golden)
    except ValueError as exc:
        assert "SHA-256" in str(exc)
    else:
        raise AssertionError("un holdout v4 modifie doit etre refuse")
    assert mod.main(["--golden", str(golden)]) == 2
    sidecar.unlink()
    try:
        mod.verify_holdout_v4_integrity(golden)
    except ValueError:
        pass
    else:
        raise AssertionError("sidecar absent = refus")
    # Un golden ordinaire n'est pas concerne par le controle.
    other = tmp_path / "golden.json"
    other.write_text("[]", encoding="utf-8")
    assert mod.load_cases(other) == []
