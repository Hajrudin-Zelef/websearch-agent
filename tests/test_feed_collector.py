"""Tests de sources/feed_collector.py (sans reseau)."""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone

import pytest

from sources import feed_collector as fc
from sources import news_rss


NOW = datetime(2026, 12, 17, 23, 0, 0, tzinfo=timezone.utc)  # 00:00 Paris, dans la fenetre


def _entry(title, link, content, published_offset_days=None):
    entry = {"title": title, "link": link, "summary": content}
    if published_offset_days is not None:
        stamp = NOW.timestamp() - published_offset_days * 86400
        entry["published_parsed"] = time.gmtime(stamp)
    return entry


def _long(topic: str) -> str:
    return (
        f"Article detaille sur {topic}. Les equipes techniques publient des "
        "resultats, des outils et des analyses approfondies. " * 5
    )


def _paths(tmp_path):
    return {
        "feed_state_path": tmp_path / "feed_seen.json",
        "corpus_dir": tmp_path / "corpus",
        "errors_path": tmp_path / "feed_errors.jsonl",
        "lock_path": tmp_path / "collect.lock",
        "staging_root": tmp_path / "stage",
    }


def test_selection_ia_tech_par_defaut_et_filtre():
    feeds = fc.select_feeds()
    keys = [key for key, _url in feeds]
    assert "openai" in keys and "techcrunch" in keys and "arxiv_cs_ai" in keys
    assert len(keys) == len(set(keys))
    for key, url in feeds:
        assert news_rss.FEEDS.get(key) == url
    custom = fc.select_feeds(["openai", "inexistant"])
    assert [key for key, _url in custom] == ["openai"]


def test_entry_content_et_date():
    entry = {
        "title": "Titre",
        "summary": "<p>Resume &amp; details.</p>",
        "content": [{"value": "<p>Contenu <b>complet</b>.</p><p>Suite.</p>"}],
        "published_parsed": time.gmtime(1700000000),
    }
    content = fc.entry_content(entry)
    assert "Contenu complet." in content
    assert "Suite." in content
    assert "<" not in content
    assert fc.entry_published(entry) == 1700000000.0
    assert fc.entry_published({"title": "sans date"}) is None


def test_collect_feeds_filtre_fraicheur_et_plafond(tmp_path):
    p = _paths(tmp_path)
    entries = {
        news_rss.FEEDS["openai"]: [
            _entry("OpenAI annonce un modele", "https://openai.com/a", _long("IA"), 1),
            _entry("OpenAI publie des outils", "https://openai.com/b", _long("outils"), 2),
            _entry("Vieux sujet", "https://openai.com/old", _long("ancien"), 30),
        ],
    }
    added_imports = []

    def importer(stage, name):
        added_imports.append((stage, name, len(list(stage.rglob("*.md")))))
        return {"ok": True}

    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["openai"],
        days=7,
        feed_loader=lambda url: entries[url],
        importer=importer,
        now=NOW,
    )
    assert summary["ok"] is True
    assert summary["imported"] is True
    assert len(summary["added"]) == 2
    assert added_imports and added_imports[0][2] == 2
    for item in summary["added"]:
        assert item["feed"] == "openai"
        assert item["path"].startswith("openai/")
    state = json.loads(p["feed_state_path"].read_text(encoding="utf-8"))
    assert len(state["entries"]) == 2
    assert state["entries"]["openai.com/a"]["status"] == "ok"

    # Deuxieme run : rien de nouveau.
    called = []
    summary2 = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261218-veille-ia",
        feed_names=["openai"],
        feed_loader=lambda url: entries[url],
        importer=lambda stage, name: called.append(name) or {"ok": True},
        now=NOW,
    )
    assert summary2["added"] == []
    assert called == []


def test_collect_feeds_repli_fetch_si_resume_court(tmp_path):
    p = _paths(tmp_path)
    short = {"title": "Sujet court", "link": "https://example.com/p", "summary": "Trop court."}
    fetched = []

    def fetcher(url):
        fetched.append(url)
        return {"url": url, "title": "Sujet court", "content": _long("sujet"), "channel": "jina"}

    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["hackernews"],
        feed_loader=lambda url: [short],
        fetcher=fetcher,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert fetched == ["https://example.com/p"]
    assert len(summary["added"]) == 1
    assert summary["added"][0]["channel"] == "jina"
    text = next(p["staging_root"].rglob("*.md")).read_text(encoding="utf-8")
    assert 'fetch_channel: "jina"' in text


def test_collect_feeds_flux_en_erreur_isole(tmp_path):
    p = _paths(tmp_path)
    good_entries = [_entry("Article valide", "https://techcrunch.com/a", _long("tech"))]

    def loader(url):
        if "openai" in url:
            raise RuntimeError("flux mort")
        return good_entries

    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["openai", "techcrunch"],
        feed_loader=loader,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert len(summary["added"]) == 1
    assert len(summary["errors"]) == 1
    assert summary["errors"][0]["feed"] == "openai"
    error_lines = p["errors_path"].read_text(encoding="utf-8").strip().splitlines()
    assert len(error_lines) == 1
    assert "flux mort" in error_lines[0]


def test_collect_feeds_entree_bloquee_marquee_et_suivante(tmp_path):
    p = _paths(tmp_path)
    entries = [
        {"title": "Page protegee", "link": "https://example.com/protege", "summary": "court"},
        _entry("Article valide", "https://example.com/ok", _long("tech")),
    ]

    def fetcher(url):
        raise fc.collect_fetch.BlockedError("page bloquee: captcha")

    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["techcrunch"],
        feed_loader=lambda url: entries,
        fetcher=fetcher,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert len(summary["added"]) == 1
    assert len(summary["blocked"]) == 1
    state = json.loads(p["feed_state_path"].read_text(encoding="utf-8"))
    assert state["entries"]["example.com/protege"]["status"] == "blocked"
    assert state["entries"]["example.com/ok"]["status"] == "ok"
    lines = p["errors_path"].read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0])["kind"] == "blocked"

    # Run suivant : l'entree bloquee n'est pas retentee.
    summary2 = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261218-veille-ia",
        feed_names=["techcrunch"],
        feed_loader=lambda url: entries,
        fetcher=lambda url: pytest.fail("bloquee ne doit pas etre retentee"),
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary2["added"] == []
    assert summary2["blocked"] == []


def test_collect_feeds_nettoie_bruit_markdown(tmp_path):
    p = _paths(tmp_path)
    noisy = (
        "<p>Skip to main content</p><p>Toggle main menu</p>"
        "<p>Contenu redactionnel propre sur un sujet technique avec suffisamment "
        "de details pour passer la validation du corpus et rester utile. " * 3 + "</p>"
    )
    entry = {
        "title": "Article propre",
        "link": "https://example.com/propre",
        "summary": noisy,
    }
    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["techcrunch"],
        feed_loader=lambda url: [entry],
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert len(summary["added"]) == 1
    text = next(p["staging_root"].rglob("*.md")).read_text(encoding="utf-8")
    assert "Skip to main content" not in text
    assert "Toggle main menu" not in text
    assert "Contenu redactionnel propre" in text


def test_collect_feeds_dedup_proche_et_skip(tmp_path):
    p = _paths(tmp_path)
    same = _long("robotique")
    entries = [
        _entry("Robotique avancee", "https://theverge.com/a", same),
        _entry("Robotique avancee", "https://theverge.com/b", same + " Precision supplementaire."),
    ]
    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["theverge"],
        feed_loader=lambda url: entries,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert len(summary["added"]) == 1
    assert len(summary["near_duplicates"]) == 1
    state = json.loads(p["feed_state_path"].read_text(encoding="utf-8"))
    assert len(state["entries"]) == 2


def test_collect_feeds_hors_fenetre_skip_sans_effet(tmp_path):
    p = _paths(tmp_path)
    day_now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)  # 13:00 Paris
    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["openai"],
        feed_loader=lambda url: pytest.fail("aucun flux hors fenetre"),
        importer=lambda stage, name: pytest.fail("aucun import hors fenetre"),
        now=day_now,
    )
    assert summary["ok"] is True
    assert summary["skipped"] is True
    assert summary["reason"] == "hors_fenetre"
    assert not p["feed_state_path"].exists()
    assert not p["staging_root"].exists()


def test_collect_feeds_limite_globale(tmp_path):
    p = _paths(tmp_path)
    entries = [
        _entry(f"Sujet {index}", f"https://arstechnica.com/{index}", _long(f"sujet {index}"))
        for index in range(3)
    ]
    summary = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-veille-ia",
        feed_names=["arstechnica"],
        feed_loader=lambda url: entries,
        importer=lambda stage, name: {"ok": True},
        limit=1,
        now=NOW,
    )
    assert len(summary["added"]) == 1
    summary2 = fc.collect_feeds(
        feed_state_path=p["feed_state_path"],
        corpus_dir=p["corpus_dir"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261218-veille-ia",
        feed_names=["arstechnica"],
        feed_loader=lambda url: entries,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert len(summary2["added"]) == 1
    assert summary2["added"][0]["url"] != summary["added"][0]["url"]
