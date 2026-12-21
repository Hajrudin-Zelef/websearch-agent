"""Comptage mojibake : refus hors .backup, comptes par collection, exemples."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load():
    spec = importlib.util.spec_from_file_location(
        "count_mojibake", ROOT / "scripts" / "count_mojibake.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _make_db(path: Path) -> None:
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE chunks (path TEXT, corpus TEXT, title TEXT, "
        "keywords TEXT, body TEXT)"
    )
    conn.executemany(
        "INSERT INTO chunks VALUES (?, ?, ?, ?, ?)",
        [
            ("collect-a/x.md", "collect-a", "CafÃ©", "",
             "lâ€™utilisateur paie 10 â‚¬, cafÃ© fermÃ© Â¶"),
            ("collect-a/y.md", "collect-a", "Clean", "", "nothing broken here"),
            ("collect-b/z.md", "collect-b", "Titre", "rÃ©seau",
             "dÃ©jÃ  vu â€” vraiment"),
        ],
    )
    conn.commit()
    conn.close()


def test_refuse_base_sans_backup(tmp_path):
    mod = _load()
    db = tmp_path / "corpus.sqlite"
    _make_db(db)
    try:
        mod.count_mojibake(db)
    except ValueError as exc:
        assert ".backup" in str(exc)
    else:
        raise AssertionError("une base sans .backup doit etre refusee")


def test_comptes_par_collection_et_top_sequences(tmp_path):
    mod = _load()
    db = tmp_path / "corpus.backup.sqlite"
    _make_db(db)
    report = mod.count_mojibake(db)
    assert report["total_fiches"] == 3
    assert report["affected_fiches"] == 2
    a = report["by_collection"]["collect-a"]
    assert a["total_fiches"] == 2
    assert a["affected_fiches"] == 1
    assert a["occurrences"] == 6  # Ã© x3, â€™, â‚¬, Â¶
    assert 1 <= len(a["examples"]) <= 10
    assert a["examples"][0]["path"] == "collect-a/x.md"
    assert "Ã©" in a["examples"][0]["excerpt"]
    b = report["by_collection"]["collect-b"]
    assert b["affected_fiches"] == 1
    top = {row["sequence"]: row["occurrences"] for row in report["top_sequences"]}
    assert top["Ã©"] == 5
    assert top["â€™"] == 1
    assert "â€" not in top  # pas de double comptage du prefixe generique
    assert len(report["top_sequences"]) <= 20


def test_main_ecrit_le_rapport(tmp_path):
    mod = _load()
    db = tmp_path / "corpus.backup.sqlite"
    _make_db(db)
    out = tmp_path / "mojibake-report.json"
    assert mod.main(["--db", str(db), "--out", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["affected_fiches"] == 2
    assert data["db_file"] == "corpus.backup.sqlite"
