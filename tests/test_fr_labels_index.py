"""Etiquettes FR dans l'index : chargement sha-verifie et champ FTS labels_fr."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

import pytest

from sources import corpus


CHUNK_GATEWAY = """---
id: demo/gateway
title: "Enterprise Gateway Guide"
domain: demo
task: reference
keywords: ["gateway"]
---

This English guide explains how to deploy enterprise gateway appliances with
secure routing and monitoring for branch offices and remote sites. """ * 3

CHUNK_STORAGE = """---
id: demo/storage
title: "Object Storage Operations"
domain: demo
task: reference
keywords: ["storage"]
---

This English guide explains object storage operations, replication, and
erasure coding for durable backups in production environments. """ * 3

CHUNK_MISMATCH = """---
id: demo/mismatch
title: "Physical Firewall Appliance"
domain: demo
task: reference
keywords: ["firewall"]
---

This English guide explains physical firewall appliance placement, cabling,
and failover procedures for branch network security. """ * 3

CHUNK_TITLE_FR = """---
id: demo/title-fr
title: "Passerelle Guide"
domain: demo
task: reference
keywords: ["passerelle"]
---

This English guide describes enterprise network deployment and secure routing
for branch offices with a detailed configuration example. """ * 3


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _label(path: str, source_sha: str, title: str, keywords: list[str], summary: str) -> dict:
    return {
        "path": path,
        "source_sha256": source_sha,
        "title_fr": title,
        "keywords_fr": keywords,
        "summary_fr": summary,
        "model": "test",
        "prompt_version": "fr-labels-v2",
    }


def _setup(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    chunks: dict[str, str],
    labels: dict[str, list[dict]] | None = None,
):
    root = tmp_path / "corpus"
    (root / "demo").mkdir(parents=True)
    for name, text in chunks.items():
        (root / "demo" / name).write_text(text, encoding="utf-8")
    labels_root = tmp_path / "fr-labels"
    for rel, rows in (labels or {}).items():
        dest = labels_root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(
            "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
            encoding="utf-8",
        )
    monkeypatch.setattr(corpus, "CORPUS_DIR", root)
    monkeypatch.setattr(corpus, "CORPUS_OVERLAY_DIR", tmp_path / "overlay")
    monkeypatch.setattr(corpus, "INDEX_PATH", tmp_path / "index.sqlite")
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", labels_root)
    monkeypatch.setattr(corpus, "RERANK_URL", "")
    monkeypatch.setattr(corpus, "RERANK_KEY", "")
    monkeypatch.setattr(corpus, "_ready", False)
    monkeypatch.setattr(corpus, "_chunks", 0)
    return labels_root


def _labels_fr_by_path(index_path: Path) -> dict[str, str]:
    conn = sqlite3.connect(str(index_path))
    try:
        return {
            str(path): str(labels or "")
            for path, labels in conn.execute("SELECT path, labels_fr FROM chunks")
        }
    finally:
        conn.close()


def test_labels_fr_chargees_depuis_muse_pilot_et_batches_avec_sha(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    chunks = {
        "gateway.md": CHUNK_GATEWAY,
        "storage.md": CHUNK_STORAGE,
        "mismatch.md": CHUNK_MISMATCH,
    }
    labels_root = _setup(
        tmp_path,
        monkeypatch,
        chunks,
        {
            "muse-pilot/labels.jsonl": [
                _label(
                    "demo/gateway.md",
                    _sha(CHUNK_GATEWAY),
                    "Passerelle d'entreprise",
                    ["passerelle", "sécurité réseau"],
                    "Cette fiche décrit la passerelle d'entreprise et sa sécurité réseau.",
                ),
            ],
            "muse-batch-001/labels.jsonl": [
                _label(
                    "demo/storage.md",
                    _sha(CHUNK_STORAGE),
                    "Stockage objet",
                    ["stockage objet", "durabilité"],
                    "Cette fiche explique les opérations de stockage objet.",
                ),
                _label(
                    "demo/mismatch.md",
                    "0" * 64,
                    "Pare-feu unique",
                    ["parefeu"],
                    "Résumé qui ne doit pas être indexé sans sha correspondant.",
                ),
            ],
        },
    )
    assert labels_root.is_dir()
    corpus.build_index(force=True)

    labels_fr = _labels_fr_by_path(corpus.INDEX_PATH)
    assert "Passerelle d'entreprise" in labels_fr["demo/gateway.md"]
    assert "sécurité réseau" in labels_fr["demo/gateway.md"]
    assert "Cette fiche décrit la passerelle" in labels_fr["demo/gateway.md"]
    assert "Stockage objet" in labels_fr["demo/storage.md"]
    assert "opérations de stockage objet" in labels_fr["demo/storage.md"]
    assert labels_fr["demo/mismatch.md"] == ""

    res = corpus.search("passerelle", limit=3)
    assert res["hits"] and res["hits"][0]["path"] == "demo/gateway.md"
    res_mismatch = corpus.search("parefeu", limit=3)
    assert all(hit["path"] != "demo/mismatch.md" for hit in res_mismatch["hits"])


def test_labels_fr_lit_dossier_persistant_jsonl_uniquement(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _setup(tmp_path, monkeypatch, {
        "gateway.md": CHUNK_GATEWAY,
        "storage.md": CHUNK_STORAGE,
    })
    persist = tmp_path / "persist-labels"
    persist.mkdir()
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", persist)
    (persist / "labels.jsonl").write_text(
        json.dumps(
            _label(
                "demo/gateway.md",
                _sha(CHUNK_GATEWAY),
                "Passerelle persistante",
                ["passerelle"],
                "Résumé persistant de la passerelle.",
            ),
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    for name in ("ignore.md", "ignore.json"):
        (persist / name).write_text(
            json.dumps(
                _label(
                    "demo/storage.md",
                    _sha(CHUNK_STORAGE),
                    "Stockage interdit",
                    ["stockage"],
                    "Résumé qui ne doit pas être lu.",
                ),
                ensure_ascii=False,
            )
            + "\n",
            encoding="utf-8",
        )
    corpus.build_index(force=True)
    labels_fr = _labels_fr_by_path(corpus.INDEX_PATH)
    assert "Passerelle persistante" in labels_fr["demo/gateway.md"]
    assert labels_fr["demo/storage.md"] == ""


def test_labels_fr_lit_opencode_rest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _setup(
        tmp_path,
        monkeypatch,
        {"gateway.md": CHUNK_GATEWAY},
        {
            "opencode-rest/labels.jsonl": [
                _label(
                    "demo/gateway.md",
                    _sha(CHUNK_GATEWAY),
                    "Passerelle OpenCode",
                    ["passerelle"],
                    "Résumé OpenCode de la passerelle.",
                ),
            ],
        },
    )
    corpus.build_index(force=True)
    labels_fr = _labels_fr_by_path(corpus.INDEX_PATH)
    assert "Passerelle OpenCode" in labels_fr["demo/gateway.md"]


def test_labels_fr_mise_a_jour_sans_modifier_le_corpus(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _setup(tmp_path, monkeypatch, {"gateway.md": CHUNK_GATEWAY})
    corpus.build_index(force=True)
    assert _labels_fr_by_path(corpus.INDEX_PATH)["demo/gateway.md"] == ""

    labels_root = tmp_path / "fr-labels"
    dest = labels_root / "muse-batch-002" / "labels.jsonl"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(
        json.dumps(
            _label(
                "demo/gateway.md",
                _sha(CHUNK_GATEWAY),
                "Passerelle d'entreprise",
                ["passerelle"],
                "Résumé de la passerelle d'entreprise.",
            ),
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    result = corpus.build_index()
    assert result["updated"] == 1
    assert "Passerelle d'entreprise" in _labels_fr_by_path(corpus.INDEX_PATH)["demo/gateway.md"]

    dest.write_text(
        json.dumps(
            _label(
                "demo/gateway.md",
                _sha(CHUNK_GATEWAY),
                "Passerelle d'entreprise v2",
                ["passerelle"],
                "Résumé mis à jour de la passerelle.",
            ),
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    result2 = corpus.build_index()
    assert result2["updated"] == 1
    assert "Passerelle d'entreprise v2" in _labels_fr_by_path(corpus.INDEX_PATH)["demo/gateway.md"]


def test_labels_fr_absentes_ne_changent_rien_et_schema_separe(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _setup(tmp_path, monkeypatch, {"gateway.md": CHUNK_GATEWAY})
    corpus.build_index(force=True)
    labels_fr = _labels_fr_by_path(corpus.INDEX_PATH)
    assert labels_fr["demo/gateway.md"] == ""
    res = corpus.search("enterprise gateway", limit=3)
    assert res["hits"] and res["hits"][0]["path"] == "demo/gateway.md"

    conn = sqlite3.connect(str(corpus.INDEX_PATH))
    try:
        fts_cols = [row[1] for row in conn.execute("PRAGMA table_info(chunks_fts)")]
    finally:
        conn.close()
    assert "labels_fr" in fts_cols
    assert corpus.SCHEMA_VERSION == 4
    assert corpus.BM25_WEIGHTS[0] == 3.0
    assert corpus.BM25_WEIGHTS[-1] == 1.5
    assert corpus.BM25_WEIGHTS[-1] < corpus.BM25_WEIGHTS[0]


def test_migration_v3_ajoute_labels_fr_et_reconstruit_fts(tmp_path: Path):
    db = tmp_path / "v3.sqlite"
    conn = sqlite3.connect(str(db))
    conn.executescript(
        """
        CREATE TABLE chunks (
          id INTEGER PRIMARY KEY,
          path TEXT UNIQUE NOT NULL,
          corpus TEXT NOT NULL,
          doc_id TEXT NOT NULL DEFAULT '',
          title TEXT NOT NULL DEFAULT '',
          keywords TEXT NOT NULL DEFAULT '',
          domain TEXT NOT NULL DEFAULT '',
          task TEXT NOT NULL DEFAULT '',
          role TEXT NOT NULL DEFAULT '',
          section TEXT NOT NULL DEFAULT '',
          actors TEXT NOT NULL DEFAULT '',
          dates TEXT NOT NULL DEFAULT '',
          source TEXT NOT NULL DEFAULT '',
          source_anchor TEXT NOT NULL DEFAULT '',
          source_lines TEXT NOT NULL DEFAULT '[]',
          sha256 TEXT NOT NULL,
          base_sha TEXT NOT NULL DEFAULT '',
          layer TEXT NOT NULL DEFAULT 'base',
          body TEXT NOT NULL,
          body_len INTEGER NOT NULL DEFAULT 0,
          tokens_est INTEGER NOT NULL DEFAULT 0,
          created_at REAL NOT NULL DEFAULT 0,
          updated_at REAL NOT NULL DEFAULT 0
        );
        CREATE VIRTUAL TABLE chunks_fts USING fts5(
          title, keywords, body, domain, actors, section,
          content='chunks', content_rowid='id',
          tokenize='unicode61 remove_diacritics 2'
        );
        INSERT INTO chunks(
          path, corpus, title, keywords, domain, task, role, section, actors,
          dates, source, source_anchor, source_lines, sha256, base_sha, layer,
          body, body_len, tokens_est, created_at, updated_at
        ) VALUES (
          'demo/old.md', 'demo', 'Passerelle Guide', '', 'demo', 'reference',
          '', '', '', '', '', '', '[]', 'abc', '', 'base',
          'This English body explains gateway routing for branch offices.',
          64, 16, 1.0, 1.0
        );
        INSERT INTO chunks_fts(rowid, title, keywords, body, domain, actors, section)
        VALUES (1, 'Passerelle Guide', '', 'This English body explains gateway routing for branch offices.', 'demo', '', '');
        PRAGMA user_version=3;
        """
    )
    conn.commit()
    corpus._migrate(conn)
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 4
    columns = {row[1] for row in conn.execute("PRAGMA table_info(chunks)")}
    assert "labels_fr" in columns
    assert conn.execute("SELECT labels_fr FROM chunks WHERE path='demo/old.md'").fetchone()[0] == ""
    fts_cols = [row[1] for row in conn.execute("PRAGMA table_info(chunks_fts)")]
    assert "labels_fr" in fts_cols
    hit = conn.execute(
        "SELECT c.path FROM chunks_fts JOIN chunks c ON c.id = chunks_fts.rowid "
        "WHERE chunks_fts MATCH ?",
        ('"passerelle"',),
    ).fetchone()
    assert hit is not None and hit[0] == "demo/old.md"
    conn.close()


def test_labels_fr_poids_inferieur_au_titre(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    _setup(
        tmp_path,
        monkeypatch,
        {"title.md": CHUNK_TITLE_FR, "gateway.md": CHUNK_GATEWAY},
        {
            "muse-pilot/labels.jsonl": [
                _label(
                    "demo/gateway.md",
                    _sha(CHUNK_GATEWAY),
                    "Passerelle d'entreprise",
                    ["passerelle"],
                    "Résumé de la passerelle d'entreprise.",
                ),
            ],
        },
    )
    corpus.build_index(force=True)
    res = corpus.search("passerelle", limit=3)
    paths = [hit["path"] for hit in res["hits"]]
    assert paths[:2] == ["demo/title.md", "demo/gateway.md"]
