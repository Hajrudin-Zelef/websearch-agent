"""Soak : calcul des percentiles et agrégation sans réseau."""

from __future__ import annotations

from scripts import soak


def test_percentile_is_empty_safe():
    assert soak.percentile([], 0.5) == 0.0
    assert soak.percentile([12.0], 0.95) == 12.0


def test_percentile_nearest_rank():
    values = [10.0, 20.0, 30.0, 40.0]
    assert soak.percentile(values, 0.50) == 20.0
    assert soak.percentile(values, 0.95) == 40.0


def test_run_counts_ok_and_errors(monkeypatch):
    responses = iter([(200, 10.0), (500, 20.0), (0, 30.0)])
    monkeypatch.setattr(soak, "hit", lambda url, timeout: next(responses))

    summary = soak.run("http://exemple", ["/health"], 3, 1.0)

    assert summary["requests"] == 3
    assert summary["ok"] == 1
    assert summary["errors"] == 2
    assert summary["by_path"]["/health"]["errors"] == 2
    assert summary["by_path"]["/health"]["p95"] == 30.0
