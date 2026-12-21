"""Etiquetage FR automatique apres collecte : selection, limites, fail-open, log."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from sources import corpus

ROOT = Path(__file__).resolve().parent.parent
EN_BODY = (
    "The controller manages the access points and the switches for the whole "
    "site and shows the clients that are connected on each port of the "
    "network. It can update the firmware of every device from a single page "
    "and the settings are saved on the controller itself for the admins."
)
FR_BODY = (
    "Le controleur gere les points d'acces et les commutateurs du site et "
    "affiche les clients connectes sur chaque port du reseau local. Il peut "
    "mettre a jour le micrologiciel de tous les equipements depuis une page."
)
NOW = datetime(2026, 12, 21, 10, 0, 0, tzinfo=timezone.utc)


def _load():
    spec = importlib.util.spec_from_file_location(
        "auto_fr_labels", ROOT / "scripts" / "auto_fr_labels.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _make_db(path: Path, rows: list[tuple]) -> None:
    conn = sqlite3.connect(str(path))
    conn.execute(
        "CREATE TABLE chunks (path TEXT, corpus TEXT, title TEXT, body TEXT, "
        "sha256 TEXT, updated_at REAL)"
    )
    conn.executemany("INSERT INTO chunks VALUES (?, ?, ?, ?, ?, ?)", rows)
    conn.commit()
    conn.close()


def _label_for(row: dict, suffix: str = "") -> dict:
    return {
        "path": row["path"],
        "source_sha256": row["sha256"],
        "title_fr": "Passerelle d'entreprise" + suffix,
        "keywords_fr": ["Passerelle", "réseau local", "points d'accès",
                        "commutateurs", "micrologiciel"],
        "summary_fr": (
            "Cette fiche présente la passerelle d'entreprise et ses points "
            "d'accès. Elle décrit aussi la mise à jour du micrologiciel."
        ),
        "model": "deepseek-v4.1-flash",
        "prompt_version": "fr-labels-v2",
        "generated_at": "2026-12-21T10:00:00Z",
    }


def test_selection_en_sans_etiquette_sha_valide_et_limite(tmp_path: Path):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-a/old.md", "collect-a", "Old", EN_BODY, "sha-old", 10.0),
        ("collect-a/new.md", "collect-a", "New", EN_BODY, "sha-new", 200.0),
        ("collect-a/fr.md", "collect-a", "Guide", FR_BODY, "sha-fr", 300.0),
        ("collect-a/valid.md", "collect-a", "Valid", EN_BODY, "sha-valid", 400.0),
        ("collect-a/wrongsha.md", "collect-a", "Wrong", EN_BODY, "sha-wrong", 150.0),
    ])
    label_shas = {
        "collect-a/valid.md": "sha-valid",
        "collect-a/wrongsha.md": "other-sha",
    }
    selected = mod.select_unlabeled_en(db, label_shas, limit=10)
    assert {row["path"] for row in selected} == {
        "collect-a/old.md", "collect-a/new.md", "collect-a/wrongsha.md"
    }
    assert [row["path"] for row in selected] == [
        "collect-a/new.md", "collect-a/wrongsha.md", "collect-a/old.md"
    ]
    limited = mod.select_unlabeled_en(db, label_shas, limit=2)
    assert [row["path"] for row in limited] == [
        "collect-a/new.md", "collect-a/wrongsha.md"
    ]


def test_selection_filtre_sur_collection_importee(tmp_path: Path):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-old/a.md", "collect-old", "Old", EN_BODY, "sha-old", 30.0),
        ("collect-new/b.md", "collect-new", "New", EN_BODY, "sha-new", 20.0),
        ("collect-new/fr.md", "collect-new", "FR", FR_BODY, "sha-fr", 40.0),
    ])
    selected = mod.select_unlabeled_en(
        db, {}, limit=10, collection="collect-new"
    )
    assert [row["path"] for row in selected] == ["collect-new/b.md"]


def test_appel_auto_filtre_collection_et_ignore_backlog(tmp_path: Path, monkeypatch):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-old/a.md", "collect-old", "Old", EN_BODY, "sha-old", 30.0),
        ("collect-new/b.md", "collect-new", "New", EN_BODY, "sha-new", 20.0),
    ])
    persist = tmp_path / "persistent" / "labels.jsonl"
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", tmp_path / "empty-eval")
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", persist.parent)
    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: None)
    calls = []

    def fake_runner(rows, work_dir, concurrency):
        calls.append([row["path"] for row in rows])
        return {"labels": [_label_for(row) for row in rows],
                "attempted": len(rows), "rejected": 0, "ok": True}

    summary = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=500,
        usage_getter=lambda: 10.0, runner=fake_runner,
        indexer=lambda: None, now=NOW, collection="collect-new",
    )
    assert summary["labeled"] == 1
    assert summary["collection"] == "collect-new"
    assert calls == [["collect-new/b.md"]]


def test_appel_auto_persiste_jsonl_appelle_indexeur_et_log(tmp_path: Path, monkeypatch):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-a/a.md", "collect-a", "A", EN_BODY, "sha-a", 10.0),
        ("collect-a/b.md", "collect-a", "B", EN_BODY, "sha-b", 20.0),
        ("collect-a/c.md", "collect-a", "C", EN_BODY, "sha-c", 30.0),
    ])
    persist = tmp_path / "persistent" / "labels.jsonl"
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", tmp_path / "empty-eval")
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", persist.parent)
    runner_calls = []
    index_calls = []
    logs = []

    def fake_runner(rows, work_dir, concurrency):
        runner_calls.append(([r["path"] for r in rows], concurrency))
        assert work_dir.is_dir()
        return {
            "labels": [_label_for(row) for row in rows],
            "attempted": len(rows),
            "rejected": 0,
            "errors_by_type": {},
            "ok": True,
        }

    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: logs.append((args, kwargs)))
    summary = mod.run_auto_fr_labels(
        index_path=db,
        persist_path=persist,
        max_per_night=2,
        usage_getter=lambda: 12.0,
        runner=fake_runner,
        indexer=lambda: index_calls.append(True),
        batch_size=10,
        now=NOW,
        concurrency=4,
    )
    assert summary["labeled"] == 2
    assert summary["rejected"] == 0
    assert summary["opencode_weekly_percent"] == 12.0
    assert runner_calls == [(["collect-a/c.md", "collect-a/b.md"], 4)]
    assert index_calls == [True]
    lines = [l for l in persist.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 2
    assert [json.loads(l)["path"] for l in lines] == ["collect-a/c.md", "collect-a/b.md"]
    assert [p.name for p in persist.parent.iterdir()] == ["labels.jsonl"]
    assert len(logs) == 1


def test_plafond_500_par_nuit_respecte_entre_deux_passages(tmp_path: Path, monkeypatch):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-a/a.md", "collect-a", "A", EN_BODY, "sha-a", 10.0),
        ("collect-a/b.md", "collect-a", "B", EN_BODY, "sha-b", 20.0),
        ("collect-a/c.md", "collect-a", "C", EN_BODY, "sha-c", 30.0),
    ])
    persist = tmp_path / "persistent" / "labels.jsonl"
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", tmp_path / "empty-eval")
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", persist.parent)
    calls = []

    def fake_runner(rows, work_dir, concurrency):
        calls.append(len(rows))
        return {"labels": [_label_for(row) for row in rows],
                "attempted": len(rows), "rejected": 0, "ok": True}

    logs = []
    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: logs.append((args, kwargs)))
    first = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=2,
        usage_getter=lambda: 10.0, runner=fake_runner,
        indexer=lambda: None, batch_size=10, now=NOW,
        concurrency=4,
    )
    assert first["labeled"] == 2
    second = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=2,
        usage_getter=lambda: 10.0, runner=fake_runner,
        indexer=lambda: None, batch_size=10, now=NOW,
        concurrency=4,
    )
    assert second["labeled"] == 0
    assert second["skipped_reason"] == "quota_nuit"
    assert calls == [2]
    assert len(logs) == 2


def test_arret_si_compteur_hebdomadaire_depasse_60(tmp_path: Path, monkeypatch):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-a/a.md", "collect-a", "A", EN_BODY, "sha-a", 10.0),
        ("collect-a/b.md", "collect-a", "B", EN_BODY, "sha-b", 20.0),
    ])
    persist = tmp_path / "persistent" / "labels.jsonl"
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", tmp_path / "empty-eval")
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", persist.parent)
    calls = []
    values = iter([10.0, 61.0])
    logs = []
    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: logs.append((args, kwargs)))

    def fake_runner(rows, work_dir, concurrency):
        calls.append(len(rows))
        return {"labels": [_label_for(row) for row in rows],
                "attempted": len(rows), "rejected": 0, "ok": True}

    summary = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=500,
        usage_getter=lambda: next(values), runner=fake_runner,
        indexer=lambda: None, batch_size=1, now=NOW, concurrency=4,
    )
    assert calls == [1]
    assert summary["labeled"] == 1
    assert summary["opencode_weekly_percent"] == 61.0
    assert len(logs) == 1

    blocked = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=500,
        usage_getter=lambda: 60.1, runner=lambda *a: pytest.fail("ne doit pas etre appele"),
        indexer=lambda: None, now=NOW,
    )
    assert blocked["labeled"] == 0
    assert blocked["skipped_reason"] == "opencode_weekly_limite"


def test_api_en_echec_continue_sans_etiquette_et_log(tmp_path: Path, monkeypatch):
    mod = _load()
    db = tmp_path / "index.backup.sqlite"
    _make_db(db, [
        ("collect-a/a.md", "collect-a", "A", EN_BODY, "sha-a", 10.0),
    ])
    persist = tmp_path / "persistent" / "labels.jsonl"
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", tmp_path / "empty-eval")
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", persist.parent)
    logs = []
    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: logs.append((args, kwargs)))

    def failing_runner(rows, work_dir, concurrency):
        raise RuntimeError("API OpenCode indisponible")

    summary = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=500,
        usage_getter=lambda: 10.0, runner=failing_runner,
        indexer=lambda: pytest.fail("indexeur ne doit pas etre appele"),
        now=NOW,
    )
    assert summary["ok"] is False
    assert summary["labeled"] == 0
    assert "API OpenCode indisponible" in summary["error"]
    assert not persist.exists()
    assert len(logs) == 1

    unavailable = mod.run_auto_fr_labels(
        index_path=db, persist_path=persist, max_per_night=500,
        usage_getter=lambda: None,
        runner=lambda *a: pytest.fail("ne doit pas etre appele"),
        indexer=lambda: None, now=NOW,
    )
    assert unavailable["skipped_reason"] == "opencode_usage_indisponible"
    assert len(logs) == 2


def test_after_import_ne_leve_jamais(tmp_path: Path, monkeypatch):
    mod = _load()
    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: None)
    def boom(**kwargs):
        raise RuntimeError("boom")
    monkeypatch.setattr(mod, "run_auto_fr_labels", boom)
    result = mod.after_import()
    assert result["ok"] is False
    assert "boom" in result["error"]


def test_append_refuse_extension_non_jsonl(tmp_path: Path):
    mod = _load()
    with pytest.raises(ValueError):
        mod.append_labels_jsonl(tmp_path / "labels.md", [])


def test_usage_hebdo_open_code_parse_et_echec_silencieux():
    mod = _load()
    seen = []

    def transport(url, headers, timeout):
        seen.append((url, headers, timeout))
        return 200, {"usage": {
            "rolling": {"percent": 10},
            "weekly": {"percent": 9},
            "monthly": {"percent": 16},
        }}

    assert mod.fetch_weekly_usage_percent("test-key", transport=transport) == 9.0
    assert seen[0][0] == "https://opencode.ai/inference/go/v1/usage"
    assert seen[0][1]["Authorization"] == "Bearer test-key"
    assert seen[0][1]["x-opencode-session"]
    assert mod.fetch_weekly_usage_percent("", transport=transport) is None
    assert mod.fetch_weekly_usage_percent(
        "test-key", transport=lambda *a: (503, {})
    ) is None
    assert mod.fetch_weekly_usage_percent(
        "test-key", transport=lambda *a: (200, {"usage": {"weekly": {}}})
    ) is None


def test_default_runner_lance_le_script_et_trie_les_etiquettes(
    tmp_path: Path, monkeypatch
):
    mod = _load()
    rows = [
        {"path": "collect-a/b.md", "corpus": "collect-a", "title": "B",
         "body": EN_BODY, "sha256": "sha-b"},
        {"path": "collect-a/a.md", "corpus": "collect-a", "title": "A",
         "body": EN_BODY, "sha256": "sha-a"},
    ]
    captured = {}

    class _Proc:
        returncode = 0
        stdout = ""
        stderr = ""

    def fake_run(cmd, **kwargs):
        captured["cmd"] = cmd
        db = Path(cmd[cmd.index("--db") + 1])
        assert db.name == "batch.backup.sqlite"
        conn = sqlite3.connect(str(db))
        assert conn.execute(
            "SELECT path FROM chunks ORDER BY path"
        ).fetchall() == [("collect-a/a.md",), ("collect-a/b.md",)]
        conn.close()
        out = Path(cmd[cmd.index("--out") + 1])
        out.mkdir(parents=True, exist_ok=True)
        labels = [
            dict(_label_for(rows[1]), path="collect-a/a.md",
                 source_sha256="sha-a"),
            dict(_label_for(rows[0]), path="collect-a/b.md",
                 source_sha256="sha-b"),
        ]
        (out / "checkpoint.jsonl").write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in labels) + "\n",
            encoding="utf-8",
        )
        (out / "rejects.jsonl").write_text(
            json.dumps({"path": "collect-a/c.md"}) + "\n", encoding="utf-8"
        )
        report = Path(cmd[cmd.index("--report") + 1])
        report.write_text(json.dumps({
            "attempted": 3,
            "errors_by_type": {"429": 1},
        }), encoding="utf-8")
        return _Proc()

    monkeypatch.setattr(mod.subprocess, "run", fake_run)
    result = mod.default_runner(rows, tmp_path / "work", 4)
    cmd = captured["cmd"]
    assert cmd[1] == str(ROOT / "scripts" / "run_fr_labels.py")
    assert cmd[cmd.index("--concurrency") + 1] == "4"
    assert "--no-exclude-holdout" in cmd
    assert [label["path"] for label in result["labels"]] == [
        "collect-a/b.md", "collect-a/a.md",
    ]
    assert result["attempted"] == 3
    assert result["rejected"] == 1
    assert result["errors_by_type"] == {"429": 1}


def test_mise_a_jour_incrementale_index_sur_copie_backup(
    tmp_path: Path, monkeypatch
):
    mod = _load()
    monkeypatch.setattr(corpus, "CORPUS_DIR", tmp_path / "corpus")
    monkeypatch.setattr(corpus, "CORPUS_OVERLAY_DIR", tmp_path / "overlay")
    monkeypatch.setattr(corpus, "FR_LABELS_ROOT", tmp_path / "empty-eval")
    monkeypatch.setattr(corpus, "FR_LABELS_PERSIST_ROOT", tmp_path / "persist")
    monkeypatch.setattr(corpus, "RERANK_URL", "")
    monkeypatch.setattr(corpus, "RERANK_KEY", "")
    monkeypatch.setattr(corpus, "_ready", False)
    monkeypatch.setattr(corpus, "_chunks", 0)
    chunk = (
        "---\nid: demo/gateway\ntitle: \"Enterprise Gateway Guide\"\n"
        "domain: demo\ntask: reference\nkeywords: [\"gateway\"]\n---\n\n"
        + EN_BODY + "\n"
    )
    (tmp_path / "corpus" / "demo").mkdir(parents=True)
    (tmp_path / "corpus" / "demo" / "gateway.md").write_text(
        chunk, encoding="utf-8"
    )
    monkeypatch.setattr(corpus, "INDEX_PATH", tmp_path / "index.sqlite")
    corpus.build_index(force=True)
    backup = tmp_path / "index.backup.sqlite"
    backup.write_bytes(corpus.INDEX_PATH.read_bytes())
    monkeypatch.setattr(corpus, "INDEX_PATH", backup)
    monkeypatch.setattr(corpus, "_ready", True)
    monkeypatch.setattr(corpus, "_chunks", 1)
    sha = corpus._sha_text(chunk)
    record = {
        "path": "demo/gateway.md",
        "source_sha256": sha,
        "title_fr": "Passerelle d'entreprise",
        "keywords_fr": ["passerelle", "réseau local"],
        "summary_fr": "Cette fiche décrit la passerelle d'entreprise.",
    }
    wrong = dict(record, source_sha256="0" * 64, title_fr="Ne doit pas entrer")
    result = mod.update_index_labels(backup, [record, wrong])
    assert result["updated"] == 1
    conn = sqlite3.connect(str(backup))
    value = conn.execute(
        "SELECT labels_fr FROM chunks WHERE path=?", ("demo/gateway.md",)
    ).fetchone()[0]
    conn.close()
    assert "Passerelle d'entreprise" in value
    assert "Ne doit pas entrer" not in value
    hits = corpus.search("passerelle", limit=3)["hits"]
    assert hits and hits[0]["path"] == "demo/gateway.md"
