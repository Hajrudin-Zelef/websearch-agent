"""Tests de pertinence /search, routage news et flux RSS."""

from __future__ import annotations

import time

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from routes import api as api_mod
from sources import news_rss
from sources.clean import filter_relevant_results, relevance_terms
from sources.router import route_query


def _make_client(monkeypatch, rows=None, error=None, tools=None, group="gratuit"):
    tools = list(tools or ["exa_search"])
    monkeypatch.setattr(
        "sources.router.route_query",
        lambda q, pick_tool=True: {
            "tools": tools if pick_tool else [],
            "level": 1,
            "group": group,
            "complexity_score": 0,
        },
    )

    def fake_get_source(name):
        def run(**kwargs):
            if error:
                raise RuntimeError(error)
            return list(rows or [])
        return run

    monkeypatch.setattr("sources.get_source", fake_get_source)
    api_mod.search_cache._cache.clear()
    app = FastAPI()
    app.include_router(api_mod.router)
    return TestClient(app)


def test_relevance_terms_ignore_les_mots_generiques_actualite():
    assert relevance_terms("Windows 11 news") == ["windows", "11"]
    assert relevance_terms("dernières nouvelles Windows 11") == ["windows", "11"]
    assert relevance_terms("Dernières ACTUALITÉS Windows 11") == ["windows", "11"]


def test_filter_relevant_results_garde_les_mots_de_la_requete():
    rows = [
        {"title": "Un briquet", "snippet": "briquet", "content": ""},
        {"title": "Windows 11 : nouveautés", "snippet": "mise à jour", "content": ""},
    ]
    kept = filter_relevant_results(rows, "Windows 11 news")
    assert [r["title"] for r in kept] == ["Windows 11 : nouveautés"]


@pytest.mark.parametrize("query", [
    "Windows 11 news",
    "dernières nouvelles Windows 11",
])
def test_search_windows_11_filtre_les_flux_hors_sujet(monkeypatch, query):
    rows = [
        {"title": "Un briquet mystérieux", "url": "https://wired.example/briquet",
         "snippet": "fait divers sans rapport"},
        {"title": "Windows 11 : nouvelles fonctionnalités", "url": "https://tech.example/win11",
         "snippet": "Windows 11 news et mises à jour"},
        {"title": "Muse lance un produit", "url": "https://ph.example/muse",
         "snippet": "produit du jour"},
    ]
    client = _make_client(
        monkeypatch, rows=rows, tools=["news_search"], group="autre"
    )
    response = client.get("/search", params={"q": query, "max_results": 5})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["query"] == query
    assert data["count"] == 1
    assert data["truncated"] is False
    assert [s["title"] for s in data["sources"]] == ["Windows 11 : nouvelles fonctionnalités"]
    assert set(data.keys()) == {"sources", "query", "count", "truncated"}
    assert set(data["sources"][0].keys()) == {"url", "title", "snippet", "content", "type"}


def test_search_garde_resultat_web_anglais_pour_question_francaise(monkeypatch):
    rows = [
        {"title": "Oil price today", "url": "https://oil.example/price",
         "snippet": "Brent crude oil price today", "content": ""},
    ]
    client = _make_client(monkeypatch, rows=rows, tools=["exa_search"])
    response = client.get("/search", params={"q": "prix du pétrole", "max_results": 5})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["count"] == 1
    assert data["sources"][0]["title"] == "Oil price today"


def test_search_garde_fiche_corpus_anglaise_pour_question_francaise(monkeypatch):
    from core import search_enrich
    from sources import enrich
    import clients
    import sources

    client_rec = clients.create_client("test-corpus-en", plan="standard")
    try:
        search_enrich.set_mode(client_rec["id"], "corpus")
        monkeypatch.setattr(
            "sources.router.route_query",
            lambda q, pick_tool=True: {
                "tools": ["exa_search"] if pick_tool else [],
                "level": 1,
                "group": "gratuit",
                "complexity_score": 0,
            },
        )
        monkeypatch.setattr(
            sources, "get_source",
            lambda name: (lambda **kw: [
                {"url": "https://web.example/oil", "title": "Oil price today",
                 "snippet": "Brent crude oil price today", "content": ""}
            ]),
        )
        monkeypatch.setattr(
            enrich, "corpus_rows",
            lambda query, limit=3: [
                {"url": "https://nws.test/c/oil", "title": "Oil market analysis",
                 "snippet": "Oil price outlook in English", "content": "",
                 "type": "corpus"}
            ],
        )
        api_mod.search_cache._cache.clear()
        app = FastAPI()
        app.include_router(api_mod.router)
        http = TestClient(app)
        response = http.get(
            "/search",
            params={"q": "prix du pétrole", "max_results": 5},
            headers={"X-API-Key": client_rec["api_key"]},
        )
        assert response.status_code == 200, response.text
        data = response.json()
        assert any(s["type"] == "corpus" and s["title"] == "Oil market analysis"
                   for s in data["sources"])
    finally:
        clients.delete_client(client_rec["id"])


def test_search_moteur_en_echec_renvoie_zero_et_warning_sans_rss(monkeypatch):
    client = _make_client(monkeypatch, error="timeout exa_search")
    response = client.get("/search", params={"q": "Windows 11 news", "max_results": 5})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["sources"] == []
    assert data["count"] == 0
    assert data["query"] == "Windows 11 news"
    assert data["truncated"] is False
    assert "warning" in data
    assert "exa_search" in data["warning"]
    assert "timeout" in data["warning"]


def test_warning_conserve_dans_le_cache(monkeypatch):
    client = _make_client(monkeypatch, error="timeout exa_search")
    url = "/search"
    params = {"q": "Windows 11 news", "max_results": 5}
    first = client.get(url, params=params)
    assert first.status_code == 200, first.text
    first_data = first.json()
    assert "warning" in first_data

    second = client.get(url, params=params)
    assert second.status_code == 200, second.text
    assert second.headers.get("X-Cache") == "HIT"
    second_data = second.json()
    assert second_data.get("warning") == first_data["warning"]


def test_news_search_filtre_par_termes_et_ne_complete_plus_sans_filtre(monkeypatch):
    now = time.monotonic()
    cache = {
        "wired": (now, [
            {"title": "Un briquet mystérieux", "url": "https://wired.example/1",
             "snippet": "fait divers", "source": "wired"},
        ]),
        "tech": (now, [
            {"title": "Windows 11 news: update", "url": "https://tech.example/win11",
             "snippet": "Windows 11 nouvelle version", "source": "tech"},
        ]),
    }
    monkeypatch.setattr(news_rss, "FEEDS", {
        "wired": "https://wired.example/rss",
        "tech": "https://tech.example/rss",
    })
    monkeypatch.setattr(news_rss, "_feed_cache", cache)

    for query in ("Windows 11 news", "dernières nouvelles Windows 11"):
        results = news_rss.news_search(query, max_results=5)
        assert [r["title"] for r in results] == ["Windows 11 news: update"]

    monkeypatch.setattr(news_rss, "_feed_cache", {
        "wired": (now, cache["wired"][1]),
    })
    monkeypatch.setattr(news_rss, "FEEDS", {"wired": "https://wired.example/rss"})
    assert news_rss.news_search("Windows 11 news", max_results=5) == []


@pytest.mark.parametrize("query", [
    "Windows 11 news",
    "dernières nouvelles Windows 11",
    "actualites IA",
])
def test_router_news_ne_force_plus_news_search(query):
    routing = route_query(query)
    assert routing["tools"]
    assert routing["tools"] != ["news_search"]
    assert routing["group"] != "autre"
