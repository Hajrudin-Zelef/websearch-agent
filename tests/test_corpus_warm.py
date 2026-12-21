"""Prechauffage FTS du corpus au demarrage du serveur."""

from __future__ import annotations

from pathlib import Path

from sources import corpus

ROOT = Path(__file__).resolve().parent.parent


def test_warm_search_touche_recherche_fraicheur_et_sources(monkeypatch):
    calls = []
    monkeypatch.setattr(corpus, "ensure_index", lambda: calls.append("ensure"))
    monkeypatch.setattr(
        corpus,
        "search_multi",
        lambda query, limit=3, corpus_name=None: (
            calls.append(("search", query, limit))
            or {"hits": [{"path": "demo/a.md", "title": "Demo"}]}
        ),
    )
    monkeypatch.setattr(
        corpus,
        "freshness",
        lambda: calls.append("freshness") or {"indexRunId": 1},
    )
    monkeypatch.setattr(
        corpus,
        "sources_for_paths",
        lambda paths: calls.append(("sources", list(paths))) or {},
    )
    result = corpus.warm_search()
    assert result["ok"] is True
    assert result["queries"] >= 1
    assert any(isinstance(c, tuple) and c[0] == "search" for c in calls)
    assert any(isinstance(c, tuple) and c[0] == "search"
               and "deepseek" in c[1].lower() for c in calls)
    assert "freshness" in calls
    assert any(isinstance(c, tuple) and c[0] == "sources" for c in calls)


def test_startup_prechauffe_recherche_corpus(monkeypatch):
    from fastapi.testclient import TestClient

    from server import app

    calls = []
    monkeypatch.setattr(
        corpus,
        "warm_search",
        lambda: calls.append(True) or {"ok": True, "queries": 1, "seconds": 0.01},
    )
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
    assert calls == [True]


def test_crosslingual_desactive_par_configuration():
    override = (ROOT / "docker-compose.override.yml").read_text(encoding="utf-8")
    assert "RAG_CROSSLINGUAL=1" not in override
    env_example = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "# RAG_CROSSLINGUAL=1" not in env_example
