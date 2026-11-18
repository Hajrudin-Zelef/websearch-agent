"""Tests des adaptateurs DuckDuckGo et SearXNG (sans reseau)."""

from __future__ import annotations

import sys
import types

import pytest

from sources import duckduckgo, searxng


# ─── DuckDuckGo ────────────────────────────────────────────────────────────


class _FakeDDGS:
    last: dict = {}
    payload: list = []

    def text(self, query, max_results=5, **kwargs):
        _FakeDDGS.last = {"query": query, "max_results": max_results, **kwargs}
        return list(_FakeDDGS.payload)


@pytest.fixture()
def fake_ddgs(monkeypatch: pytest.MonkeyPatch):
    module = types.ModuleType("ddgs")
    module.DDGS = _FakeDDGS
    monkeypatch.setitem(sys.modules, "ddgs", module)
    monkeypatch.setattr(duckduckgo, "_client", None)
    monkeypatch.delenv("DDG_BACKEND", raising=False)
    monkeypatch.delenv("DDG_REGION", raising=False)
    _FakeDDGS.payload = [
        {"title": "FortiGate VLAN", "href": "https://docs.fortinet.com/x", "body": "vlan trunk"},
    ]
    yield _FakeDDGS
    monkeypatch.setattr(duckduckgo, "_client", None)


def test_duckduckgo_uses_html_backend_by_default(fake_ddgs):
    results = duckduckgo.duckduckgo_search("fortigate vlan", max_results=3)
    assert results == [
        {"title": "FortiGate VLAN", "url": "https://docs.fortinet.com/x", "snippet": "vlan trunk"}
    ]
    assert fake_ddgs.last["backend"] == "html"
    assert fake_ddgs.last["region"] == "fr-fr"
    assert fake_ddgs.last["max_results"] == 3


def test_duckduckgo_honours_env_and_time_range(fake_ddgs, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("DDG_BACKEND", "auto")
    monkeypatch.setenv("DDG_REGION", "us-en")
    duckduckgo.duckduckgo_search("q", max_results=2, time_range="week")
    assert fake_ddgs.last["backend"] == "auto"
    assert fake_ddgs.last["region"] == "us-en"
    assert fake_ddgs.last["timelimit"] == "w"


def test_duckduckgo_empty_is_returned_not_raised(fake_ddgs):
    fake_ddgs.payload = []
    assert duckduckgo.duckduckgo_search("rien") == []


def test_duckduckgo_error_is_propagated(fake_ddgs, monkeypatch: pytest.MonkeyPatch):
    class Boom:
        def text(self, *args, **kwargs):
            raise RuntimeError("quota")

    monkeypatch.setattr(fake_ddgs, "text", Boom().text)
    with pytest.raises(RuntimeError):
        duckduckgo.duckduckgo_search("q")


# ─── SearXNG ───────────────────────────────────────────────────────────────


class _FakeResponse:
    def __init__(self, payload: dict):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class _FakeSession:
    def __init__(self, payload: dict):
        self.payload = payload
        self.calls: list[dict] = []

    def get(self, url, params=None, timeout=None):
        self.calls.append({"url": url, "params": params or {}, "timeout": timeout})
        return _FakeResponse(self.payload)


@pytest.fixture()
def fake_searxng(monkeypatch: pytest.MonkeyPatch):
    payload = {
        "results": [
            {"title": "A", "url": "https://a.example", "content": "x" * 400},
            {"title": "B", "url": "https://b.example", "content": "y"},
        ]
    }
    session = _FakeSession(payload)
    monkeypatch.setattr(searxng, "_get_session", lambda: session)
    monkeypatch.setattr(searxng, "_get_base_url", lambda: "http://searx.local")
    for name in ("SEARXNG_LANGUAGE", "SEARXNG_ENGINES", "SEARXNG_SAFESEARCH", "SEARXNG_CATEGORIES"):
        monkeypatch.delenv(name, raising=False)
    return session


def test_searxng_parses_and_truncates(fake_searxng):
    results = searxng.searxng_search("q", max_results=5)
    assert len(results) == 2
    assert results[0]["snippet"] == "x" * 300
    assert fake_searxng.calls[0]["url"] == "http://searx.local/search"
    assert fake_searxng.calls[0]["params"]["format"] == "json"


def test_searxng_sends_time_range_and_language(fake_searxng, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("SEARXNG_LANGUAGE", "fr-FR")
    searxng.searxng_search("q", max_results=5, time_range="month")
    params = fake_searxng.calls[0]["params"]
    assert params["time_range"] == "month"
    assert params["language"] == "fr-FR"
    assert params["safesearch"] == "0"


def test_searxng_engines_whitelist_is_optional(fake_searxng, monkeypatch: pytest.MonkeyPatch):
    searxng.searxng_search("q")
    assert "engines" not in fake_searxng.calls[0]["params"]
    fake_searxng.calls.clear()
    monkeypatch.setenv("SEARXNG_ENGINES", "google cse, wikipedia")
    searxng.searxng_search("q")
    assert fake_searxng.calls[0]["params"]["engines"] == "google cse,wikipedia"


def test_searxng_invalid_time_range_is_ignored(fake_searxng):
    searxng.searxng_search("q", time_range="siècle")
    assert "time_range" not in fake_searxng.calls[0]["params"]
