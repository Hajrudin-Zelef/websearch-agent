"""Tests de sources/collect_dedup.py (index global, ancien corpus en lecture seule)."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone

import pytest

from sources import collect_dedup as cd
from sources import collect_format as fmt
from sources import collector


OLD_CONTENT = (
    "Contenu historique deja present dans une ancienne collection manuelle. "
    "Les sujets techniques evoluent mais ce texte reste fige. " * 5
)
NEW_CONTENT = (
    "Contenu totalement nouveau sur l'astronomie et les exoplanetes lointaines. "
    "Les telescopes spatiaux observent des signaux inedits. " * 5
)
NOW = datetime(2026, 12, 17, 23, 0, 0, tzinfo=timezone.utc)


def _make_corpus_index(path, rows):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE chunks(path TEXT, corpus TEXT, title TEXT, body TEXT)")
    conn.executemany(
        "INSERT INTO chunks(path, corpus, title, body) VALUES (?,?,?,?)", rows
    )
    conn.commit()
    conn.close()


def test_content_fingerprint_ignore_titre_casse_et_espaces():
    a = cd.content_fingerprint("# Titre A\n\nBonjour   le monde\n")
    b = cd.content_fingerprint("# Autre titre\n\nbonjour le monde")
    c = cd.content_fingerprint("bonjour le monde")
    assert a == b == c
    assert a != cd.content_fingerprint("bonjour autre chose")


def test_sync_index_corpus_lecture_seule_et_lookup(tmp_path):
    corpus_db = tmp_path / "corpus.sqlite"
    _make_corpus_index(corpus_db, [
        ("collect-old/a.md", "collect-old", "A", "# A\n\n" + OLD_CONTENT),
        ("collect-old/b.md", "collect-old", "B", "# B\n\n" + NEW_CONTENT),
    ])
    before_hash = hashlib.sha256(corpus_db.read_bytes()).hexdigest()
    before_mtime = corpus_db.stat().st_mtime_ns

    index = cd.GlobalDedupIndex(tmp_path / "dedup.sqlite")
    result = index.sync_from_corpus(corpus_db)
    assert result["synced"] == 2
    assert result["source"] == "corpus_index"
    matches = index.lookup(cd.content_fingerprint("# A\n\n" + OLD_CONTENT))
    assert matches == [{"path": "collect-old/a.md", "corpus": "collect-old"}]
    assert index.lookup(cd.content_fingerprint("# Inconnu\n\nRien")) == []
    # L'ancien index n'est jamais modifie.
    assert hashlib.sha256(corpus_db.read_bytes()).hexdigest() == before_hash
    assert corpus_db.stat().st_mtime_ns == before_mtime

    # Deuxieme sync inchangee : ignoree.
    result2 = index.sync_from_corpus(corpus_db)
    assert result2["skipped"] is True
    assert result2["synced"] == 0
    assert index.count() == 2


def test_sync_repli_scan_fichiers(tmp_path):
    corpus_dir = tmp_path / "corpus"
    folder = corpus_dir / "collect-old"
    folder.mkdir(parents=True)
    text = fmt.build_chunk_markdown(
        collection="collect-old",
        title="Ancien article",
        content=OLD_CONTENT,
        source_url="https://example.com/old",
        channel="jina",
        domain="example-com",
        section="Collecte URLs",
        keywords=["ancien"],
    )
    (folder / "ancien.md").write_text(text, encoding="utf-8")
    index = cd.GlobalDedupIndex(tmp_path / "dedup.sqlite")
    result = index.sync_from_corpus(tmp_path / "absent.sqlite", corpus_dir=corpus_dir)
    assert result["source"] == "files"
    assert result["synced"] == 1
    fp = cd.content_fingerprint("# Ancien article\n\n" + OLD_CONTENT)
    assert index.lookup(fp) == [{"path": "collect-old/ancien.md", "corpus": "collect-old"}]


def test_staging_skip_doublon_global_sans_toucher_ancien(tmp_path):
    corpus_db = tmp_path / "corpus.sqlite"
    _make_corpus_index(corpus_db, [
        ("collect-old/a.md", "collect-old", "A", "# A\n\n" + OLD_CONTENT),
    ])
    old_file = tmp_path / "corpus" / "collect-old" / "a.md"
    old_file.parent.mkdir(parents=True)
    old_file.write_text("# A\n\n" + OLD_CONTENT, encoding="utf-8")
    old_bytes = old_file.read_bytes()

    index = cd.GlobalDedupIndex(tmp_path / "dedup.sqlite")
    index.sync_from_corpus(corpus_db)
    staging = collector.CollectionStaging(
        tmp_path / "stage",
        "collect-261217-urls",
        existing_collection_dir=tmp_path / "corpus" / "collect-261217-urls",
        now=NOW,
        global_index=index,
    )
    result = staging.add(
        title="Nouveau titre",
        content=OLD_CONTENT,
        source_url="https://example.com/new",
        domain="example-com",
        section="Collecte URLs",
        channel="jina",
    )
    assert result["status"] == "duplicate"
    assert "doublon global" in result["reason"]
    assert result["path"] == "collect-old/a.md"
    assert not list((tmp_path / "stage").rglob("*.md"))
    assert old_file.read_bytes() == old_bytes


def _paths(tmp_path):
    return {
        "inbox_path": tmp_path / "inbox.txt",
        "state_path": tmp_path / "state.json",
        "errors_path": tmp_path / "errors.jsonl",
        "lock_path": tmp_path / "collect.lock",
        "corpus_dir": tmp_path / "corpus",
        "staging_root": tmp_path / "stage",
        "dedup_db_path": tmp_path / "dedup.sqlite",
        "corpus_index_path": tmp_path / "corpus.sqlite",
    }


def test_collect_urls_doublon_global_ignore_et_retire_inbox(tmp_path):
    p = _paths(tmp_path)
    _make_corpus_index(p["corpus_index_path"], [
        ("collect-old/a.md", "collect-old", "A", "# A\n\n" + OLD_CONTENT),
    ])
    p["inbox_path"].write_text("https://example.com/new\n", encoding="utf-8")
    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        dedup_db_path=p["dedup_db_path"],
        corpus_index_path=p["corpus_index_path"],
        fetcher=lambda url: {
            "url": url, "title": "Nouveau titre", "content": OLD_CONTENT, "channel": "jina",
        },
        importer=lambda stage, name: pytest.fail("aucun import si doublon global"),
        now=NOW,
    )
    assert summary["ok"] is True
    assert summary["added"] == []
    assert len(summary["skipped"]) == 1
    assert "doublon global" in summary["skipped"][0]["reason"]
    assert p["inbox_path"].read_text(encoding="utf-8").strip() == ""


def test_collect_urls_nouveau_doublon_entre_deux_jours(tmp_path):
    p = _paths(tmp_path)
    _make_corpus_index(p["corpus_index_path"], [])
    imported = []

    def importer(stage, name):
        imported.append(name)
        return {"ok": True}

    p["inbox_path"].write_text("https://example.com/a\n", encoding="utf-8")
    first = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage1b",
        collection="collect-261217-urls",
        dedup_db_path=p["dedup_db_path"],
        corpus_index_path=p["corpus_index_path"],
        fetcher=lambda url: {
            "url": url, "title": "Sujet unique", "content": NEW_CONTENT, "channel": "jina",
        },
        importer=importer,
        now=NOW,
    )
    assert len(first["added"]) == 1
    assert imported == ["collect-261217-urls"]

    # Jour suivant, autre URL, meme contenu (titre different).
    p["inbox_path"].write_text("https://mirror.example.com/copie\n", encoding="utf-8")
    second = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261218-urls",
        dedup_db_path=p["dedup_db_path"],
        corpus_index_path=p["corpus_index_path"],
        fetcher=lambda url: {
            "url": url, "title": "Titre different", "content": NEW_CONTENT, "channel": "jina",
        },
        importer=lambda stage, name: pytest.fail("doublon entre jours non filtre"),
        now=datetime(2026, 12, 18, 23, 0, 0, tzinfo=timezone.utc),
    )
    assert second["added"] == []
    assert len(second["skipped"]) == 1
    assert "doublon global" in second["skipped"][0]["reason"]
    index = cd.GlobalDedupIndex(p["dedup_db_path"])
    fp = cd.content_fingerprint("# Sujet unique\n\n" + NEW_CONTENT)
    assert index.lookup(fp), "le nouveau chunk doit etre memorise dans l'index"
