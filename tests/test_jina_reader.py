"""Tests de sources/jina_reader.py (sans reseau)."""

from __future__ import annotations

import pytest

from sources import jina_reader


class _FakeResp:
    def __init__(self, text):
        self.text = text

    def raise_for_status(self):
        return None


def test_cle_absente_appel_sans_authorization(monkeypatch):
    monkeypatch.setattr(jina_reader, "get_secret", lambda name: "")
    monkeypatch.setattr(jina_reader, "validate_url_for_fetch", lambda url: {"safe": True})
    seen_headers = {}

    def fake_get(url, timeout=None, headers=None):
        seen_headers.update(headers or {})
        return _FakeResp("Title: Sans cle\n\nContenu de la page.")

    monkeypatch.setattr(jina_reader.requests, "get", fake_get)
    page = jina_reader.jina_read("https://example.com/x")
    assert "Authorization" not in seen_headers
    assert page["title"] == "Sans cle"
    assert "Contenu" in page["content"]


def test_url_privee_levee_valueerror(monkeypatch):
    monkeypatch.setattr(jina_reader, "get_secret", lambda name: "jina_test")
    with pytest.raises(ValueError):
        jina_reader.jina_read("http://127.0.0.1/rss")


def test_402_bascule_sans_cle_puis_met_en_cache(monkeypatch):
    monkeypatch.setattr(jina_reader, "_key_exhausted", False)
    monkeypatch.setattr(jina_reader, "get_secret", lambda name: "jina_test")
    monkeypatch.setattr(jina_reader, "validate_url_for_fetch", lambda url: {"safe": True})
    calls = []

    class _R402:
        status_code = 402
        text = "InsufficientBalanceError"

        def raise_for_status(self):
            raise RuntimeError("402")

    class _R200:
        status_code = 200
        text = "Title: OK\n\nContenu"

        def raise_for_status(self):
            return None

    def fake_get(url, timeout=None, headers=None):
        calls.append(dict(headers or {}))
        return _R402() if len(calls) == 1 else _R200()

    monkeypatch.setattr(jina_reader.requests, "get", fake_get)
    page = jina_reader.jina_read("https://example.com/x")
    assert page["title"] == "OK"
    assert "Authorization" in calls[0]
    assert "Authorization" not in calls[1]
    jina_reader.jina_read("https://example.com/y")
    assert "Authorization" not in calls[2]


def test_headers_target_selector_et_return_format(monkeypatch):
    monkeypatch.setattr(jina_reader, "get_secret", lambda name: "jina_test")
    monkeypatch.setattr(jina_reader, "validate_url_for_fetch", lambda url: {"safe": True})
    seen = {}

    def fake_get(url, timeout=None, headers=None):
        seen["timeout"] = timeout
        seen["headers"] = dict(headers or {})
        return _FakeResp("<html><body>ok</body></html>")

    monkeypatch.setattr(jina_reader.requests, "get", fake_get)
    jina_reader.jina_read(
        "https://example.com/x",
        target_selector="article",
        return_format="html",
        timeout=30,
    )
    assert seen["headers"]["X-Target-Selector"] == "article"
    assert seen["headers"]["X-Return-Format"] == "html"
    assert seen["timeout"] == 30


def test_parsing_title(monkeypatch):
    monkeypatch.setattr(jina_reader, "get_secret", lambda name: "jina_test")
    monkeypatch.setattr(jina_reader, "validate_url_for_fetch", lambda url: {"safe": True})

    def fake_get(url, timeout=None, headers=None):
        assert url == "https://r.jina.ai/https://example.com/x"
        assert headers["Authorization"] == "Bearer jina_test"
        return _FakeResp("Title: Hello World\n\nContenu de la page.")

    monkeypatch.setattr(jina_reader.requests, "get", fake_get)
    page = jina_reader.jina_read("https://example.com/x", max_chars=50)
    assert page["url"] == "https://example.com/x"
    assert page["title"] == "Hello World"
    assert "Contenu" in page["content"]
