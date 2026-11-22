"""
Journal des appels API : isolation de la base, rétention, anonymisation,
absence de contenu et agrégation horaire.

Ces tests utilisent une base temporaire (`API_CALLS_DB`), jamais celle de
production (`data/api_calls.db`).
"""

from __future__ import annotations

import os
import sqlite3
import time
from pathlib import Path

import pytest

from core import api_calls as ac

PROD_DB = Path(__file__).resolve().parent.parent / "data" / "api_calls.db"


def _prod_fingerprint() -> tuple[float, int]:
    if not PROD_DB.exists():
        return (0.0, 0)
    return (PROD_DB.stat().st_mtime, PROD_DB.stat().st_size)


def _rows(db: Path, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    conn = sqlite3.connect(str(db))
    conn.row_factory = sqlite3.Row
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def _scope(path: str = "/chat", method: str = "POST", client=("127.0.0.1", 1234), headers=None):
    return {
        "method": method,
        "path": path,
        "client": client,
        "headers": headers or [],
        "state": {},
    }


@pytest.fixture()
def temp_db(tmp_path):
    """Bascule le journal sur une base jetable pour le test courant."""
    db = tmp_path / "api_calls.db"
    ac.configure(db)
    yield db
    ac.configure(ac.DB_PATH)


# ─── T1 : isolation par variable d'environnement ──────────────────────────


def test_db_path_comes_from_env():
    env_path = Path(os.environ["API_CALLS_DB"]).resolve()
    assert Path(ac.DB_PATH).resolve() == env_path
    assert Path(ac.DB_PATH).resolve() != PROD_DB.resolve()


def test_configure_switches_database(temp_db):
    assert Path(ac.DB_PATH) == temp_db
    assert temp_db.exists()


def test_testclient_requests_are_recorded_in_temp_db(temp_db):
    """Le bypass historique est supprime : le chemin reel est couvert."""
    before = _prod_fingerprint()
    ac.record_http(_scope(client=("testclient", 50000)), "req-testclient", ac.new_ctx(), 200, 12.0)
    ac.flush()

    rows = _rows(temp_db, "SELECT request_id, method, route FROM api_calls")
    assert any(r["request_id"] == "req-testclient" for r in rows)
    assert _prod_fingerprint() == before


def test_flush_waits_for_pending_writes(temp_db):
    for i in range(5):
        ac.record_http(_scope(), f"req-flush-{i}", ac.new_ctx(), 200, 5.0)
    ac.flush()
    count = _rows(temp_db, "SELECT COUNT(*) AS n FROM api_calls")[0]["n"]
    assert count == 5


def test_meta_table_exists(temp_db):
    tables = {r["name"] for r in _rows(temp_db, "SELECT name FROM sqlite_master WHERE type='table'")}
    assert "api_meta" in tables
