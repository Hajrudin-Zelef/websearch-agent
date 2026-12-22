"""Tests du verrou d'ecriture partage collecte/livraisons."""

from __future__ import annotations

import importlib.util
import json
import os
import stat
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from sources import collector, feed_collector, news_rss, write_lock


ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 17, 23, 0, 0, tzinfo=timezone.utc)

LONG_TEXT = (
    "Article detaille sur les systemes et les reseaux. Les equipes techniques "
    "publient des resultats, des outils et des analyses approfondies. " * 6
)


def _load_livraisons():
    spec = importlib.util.spec_from_file_location(
        "import_livraisons_write_lock_test", ROOT / "scripts" / "import_livraisons.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_verrou_libre_puis_relache(tmp_path: Path):
    path = tmp_path / "corpus-write.lock"
    first = write_lock.CorpusWriteLock(path)
    assert first.acquire(timeout=0.0) is True
    assert path.exists()
    assert stat.S_IMODE(path.stat().st_mode) == 0o666

    second = write_lock.CorpusWriteLock(path)
    assert second.acquire(timeout=0.0) is False

    first.release()
    assert second.acquire(timeout=0.0) is True
    second.release()


def test_verrou_libre_apres_plantage(tmp_path: Path):
    path = tmp_path / "corpus-write.lock"
    code = (
        "import sys, time\n"
        f"sys.path.insert(0, {str(ROOT)!r})\n"
        "from sources.write_lock import CorpusWriteLock\n"
        "lock = CorpusWriteLock(sys.argv[1])\n"
        "assert lock.acquire(timeout=1.0)\n"
        "print('LOCKED', flush=True)\n"
        "time.sleep(60)\n"
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", code, str(path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert proc.stdout is not None
        line = proc.stdout.readline().strip()
        assert line == "LOCKED"
        proc.kill()
        proc.wait(timeout=5)
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=5)
    lock = write_lock.CorpusWriteLock(path)
    assert lock.acquire(timeout=1.0) is True
    lock.release()


def test_verrou_pris_import_livraisons_passe_son_tour(tmp_path: Path, monkeypatch):
    mod = _load_livraisons()
    lock_path = tmp_path / "corpus-write.lock"
    held = write_lock.CorpusWriteLock(lock_path)
    assert held.acquire(timeout=0.0) is True
    logs = []
    monkeypatch.setattr(mod, "log_event", lambda *args, **kwargs: logs.append((args, kwargs)))
    pulls = []
    summary = mod.run_livraisons(
        repo_dir=tmp_path / "repo",
        state_path=tmp_path / "livraisons-state.json",
        corpus_dir=tmp_path / "corpus",
        corpus_repo=tmp_path / "corpus-repo",
        dedup_db_path=tmp_path / "dedup.sqlite",
        corpus_index_path=tmp_path / "corpus.sqlite",
        write_lock_path=lock_path,
        puller=lambda path: pulls.append(path) or {"ok": True},
        importer=lambda *args: pytest.fail("import interdit quand le verrou est pris"),
        labeler=lambda *args: pytest.fail("etiquetage interdit quand le verrou est pris"),
        now=NOW,
    )
    held.release()
    assert summary["ok"] is True
    assert summary.get("skipped_reason") == "write_lock_busy"
    assert not (tmp_path / "livraisons-state.json").exists()
    assert pulls == []
    assert len(logs) == 1
    fields = logs[0][1]
    assert fields["status"] == "skipped_write_lock"
    assert fields.get("reason") == "write_lock_busy"
    assert fields.get("error", "") == ""


def test_verrou_pris_collecte_urls_attend_puis_erreur(tmp_path: Path, caplog):
    lock_path = tmp_path / "corpus-write.lock"
    held = write_lock.CorpusWriteLock(lock_path)
    assert held.acquire(timeout=0.0) is True
    inbox = tmp_path / "inbox.txt"
    inbox.write_text("https://example.com/a\n", encoding="utf-8")
    state = tmp_path / "state.json"
    errors = tmp_path / "errors.jsonl"
    with caplog.at_level("ERROR"):
        with pytest.raises(collector.CollectError, match="verrou"):
            collector.collect_urls(
                inbox_path=inbox,
                corpus_dir=tmp_path / "corpus",
                state_path=state,
                errors_path=errors,
                lock_path=tmp_path / "collect.lock",
                write_lock_path=lock_path,
                write_lock_timeout=0.05,
                staging_root=tmp_path / "stage",
                ignore_window=True,
                fetcher=lambda url: pytest.fail("fetch interdit"),
                importer=lambda *args: pytest.fail("import interdit"),
                now=NOW,
            )
    held.release()
    assert inbox.read_text(encoding="utf-8") == "https://example.com/a\n"
    assert not state.exists() and not errors.exists()
    assert "verrou" in caplog.text.lower()


def test_verrou_pris_collecte_feeds_attend_puis_erreur(tmp_path: Path, caplog):
    lock_path = tmp_path / "corpus-write.lock"
    held = write_lock.CorpusWriteLock(lock_path)
    assert held.acquire(timeout=0.0) is True
    state = tmp_path / "feed_seen.json"
    errors = tmp_path / "feed_errors.jsonl"
    with caplog.at_level("ERROR"):
        with pytest.raises(collector.CollectError, match="verrou"):
            feed_collector.collect_feeds(
                feed_state_path=state,
                corpus_dir=tmp_path / "corpus",
                errors_path=errors,
                lock_path=tmp_path / "collect.lock",
                write_lock_path=lock_path,
                write_lock_timeout=0.05,
                staging_root=tmp_path / "stage",
                ignore_window=True,
                feed_names=["openai"],
                feed_loader=lambda url: pytest.fail("chargement de flux interdit"),
                importer=lambda *args: pytest.fail("import interdit"),
                now=NOW,
            )
    held.release()
    assert not state.exists() and not errors.exists()
    assert "verrou" in caplog.text.lower()


def test_verrou_permission_erreur_claire_et_distincte_de_busy(tmp_path: Path):
    denied = tmp_path / "denied.lock"
    denied.write_text("", encoding="utf-8")
    denied.chmod(0o000)
    lock = write_lock.CorpusWriteLock(denied)
    try:
        with pytest.raises(write_lock.WriteLockPermissionError) as exc:
            lock.acquire(timeout=0.0)
        assert not isinstance(exc.value, write_lock.WriteLockBusy)
        message = str(exc.value).lower()
        assert "permission" in message or "droits" in message
        assert str(denied) in str(exc.value)
    finally:
        denied.chmod(0o600)


def test_verrou_unique_sans_auto_blocage(tmp_path: Path, monkeypatch):
    instances = []

    class RecordingLock(write_lock.CorpusWriteLock):
        def __init__(self, path) -> None:
            super().__init__(path)
            self.acquires = 0
            self.releases = 0
            instances.append(self)

        def acquire(self, timeout=0.0):
            self.acquires += 1
            return super().acquire(timeout=timeout)

        def release(self):
            self.releases += 1
            return super().release()

    monkeypatch.setattr(write_lock, "CorpusWriteLock", RecordingLock)

    # collect_urls : un seul verrou, y compris en passant par l'importeur factice.
    inbox = tmp_path / "inbox.txt"
    inbox.write_text("https://example.com/a\n", encoding="utf-8")
    summary = collector.collect_urls(
        inbox_path=inbox,
        corpus_dir=tmp_path / "corpus",
        state_path=tmp_path / "state.json",
        errors_path=tmp_path / "errors.jsonl",
        lock_path=tmp_path / "collect.lock",
        write_lock_path=tmp_path / "corpus-write.lock",
        staging_root=tmp_path / "stage-urls",
        ignore_window=True,
        fetcher=lambda url: {"title": "Article", "content": LONG_TEXT, "channel": "jina"},
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["imported"] is True
    assert len(instances) == 1
    assert (instances[0].acquires, instances[0].releases) == (1, 1)
    instances.clear()

    # collect_feeds : un seul verrou.
    entry = {"title": "OpenAI modele", "link": "https://openai.com/a", "summary": LONG_TEXT}
    feeds = {news_rss.FEEDS["openai"]: [entry]}
    summary = feed_collector.collect_feeds(
        feed_state_path=tmp_path / "feed_seen.json",
        corpus_dir=tmp_path / "corpus",
        errors_path=tmp_path / "feed_errors.jsonl",
        lock_path=tmp_path / "collect.lock",
        write_lock_path=tmp_path / "corpus-write.lock",
        staging_root=tmp_path / "stage-feeds",
        ignore_window=True,
        collection="collect-261217-veille-ia",
        feed_names=["openai"],
        feed_loader=lambda url: feeds[url],
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["imported"] is True
    assert len(instances) == 1
    assert (instances[0].acquires, instances[0].releases) == (1, 1)
    instances.clear()

    # run_livraisons : un seul verrou au niveau haut.
    mod = _load_livraisons()
    summary = mod.run_livraisons(
        repo_dir=tmp_path / "repo-absent",
        state_path=tmp_path / "livraisons-state.json",
        corpus_dir=tmp_path / "corpus",
        corpus_repo=tmp_path / "corpus-repo",
        dedup_db_path=tmp_path / "dedup.sqlite",
        corpus_index_path=tmp_path / "corpus.sqlite",
        write_lock_path=tmp_path / "corpus-write.lock",
        puller=lambda path: {"ok": True},
        importer=lambda *args: {"ok": True},
        labeler=lambda *args: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert len(instances) == 1
    assert (instances[0].acquires, instances[0].releases) == (1, 1)
    instances.clear()

    # run_import_collect est le point bas commun : il ne prend aucun verrou.
    monkeypatch.setattr(
        collector.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(args[0], 0, "", ""),
    )
    result = collector.run_import_collect(
        tmp_path / "stage",
        "collect-test",
        corpus_dir=tmp_path / "corpus",
        repo_dir=tmp_path / "corpus-repo",
        trigger_fr_labels=False,
    )
    assert result["ok"] is True
    assert instances == []
