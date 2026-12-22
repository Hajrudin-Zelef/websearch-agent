"""Tests du push automatique de nevadots-corpus (sans reseau)."""

from __future__ import annotations

import importlib.util
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

from sources import collector, feed_collector, news_rss, write_lock


ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 22, 22, 30, 0, tzinfo=timezone.utc)
LONG_TEXT = (
    "Article detaille sur les systemes et les reseaux. Les equipes techniques "
    "publient des resultats, des outils et des analyses approfondies. " * 6
)


def _git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def _init_repo(tmp_path: Path) -> tuple[Path, Path]:
    remote = tmp_path / "remote.git"
    repo = tmp_path / "repo"
    subprocess.run(
        ["git", "init", "--bare", "--initial-branch=main", str(remote)],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        ["git", "init", "-b", "main", str(repo)],
        check=True,
        capture_output=True,
        text=True,
    )
    _git(repo, "config", "user.email", "test@example.invalid")
    _git(repo, "config", "user.name", "Test")
    (repo / "README.md").write_text("base\n", encoding="utf-8")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-m", "base")
    _git(repo, "remote", "add", "origin", str(remote))
    _git(repo, "push", "-u", "origin", "main")
    return repo, remote


def _add_commit(repo: Path, name: str = "new.md") -> str:
    (repo / name).write_text("nouvelle fiche\n", encoding="utf-8")
    _git(repo, "add", name)
    _git(repo, "commit", "-m", f"collecte {name}")
    return _git(repo, "rev-parse", "HEAD")


def _load_livraisons():
    spec = importlib.util.spec_from_file_location(
        "import_livraisons_push_test", ROOT / "scripts" / "import_livraisons.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_isolation_corpus_repo_empeche_push_reel():
    repo = Path(collector.default_paths()["repo"])
    assert repo.resolve() != Path("/home/sam/nevadots-corpus").resolve()
    assert not (repo / ".git").exists()
    result = collector.push_corpus_repo(repo)
    assert result == {"ok": True, "status": "skipped", "ahead": 0, "error": ""}


def test_push_corpus_repo_pousse_les_commits_en_attente(tmp_path: Path):
    repo, remote = _init_repo(tmp_path)
    head = _add_commit(repo)
    result = collector.push_corpus_repo(repo)
    assert result["ok"] is True
    assert result["status"] == "ok"
    assert result["ahead"] == 1
    assert _git(repo, "rev-parse", "refs/remotes/origin/main") == head
    assert _git(remote, "rev-parse", "refs/heads/main") == head

    again = collector.push_corpus_repo(repo)
    assert again["ok"] is True
    assert again["status"] == "skipped"
    assert again["ahead"] == 0


def test_push_corpus_repo_jamais_de_force_et_log_erreur(tmp_path: Path, monkeypatch):
    repo, remote = _init_repo(tmp_path)
    # Un autre clone pousse un commit divergent sur main : le push local doit
    # echouer sans jamais forcer ni ecraser le distant.
    other = tmp_path / "other"
    subprocess.run(
        ["git", "clone", str(remote), str(other)],
        check=True,
        capture_output=True,
        text=True,
    )
    _git(other, "config", "user.email", "other@example.invalid")
    _git(other, "config", "user.name", "Other")
    (other / "other.md").write_text("distant\n", encoding="utf-8")
    _git(other, "add", "other.md")
    _git(other, "commit", "-m", "distant")
    _git(other, "push", "origin", "main")
    remote_head = _git(remote, "rev-parse", "refs/heads/main")

    local_head = _add_commit(repo, "local.md")
    logs = []
    monkeypatch.setattr(
        collector,
        "log_event",
        lambda *args, **kwargs: logs.append((args, kwargs)),
    )
    real_run = collector.subprocess.run
    commands = []

    def spy_run(cmd, *args, **kwargs):
        commands.append(list(cmd))
        return real_run(cmd, *args, **kwargs)

    monkeypatch.setattr(collector.subprocess, "run", spy_run)
    result = collector.push_corpus_repo(repo)
    assert result["ok"] is False
    assert result["status"] == "error"
    assert result["error"]
    push_cmd = next(cmd for cmd in commands if "push" in cmd)
    assert "--force" not in push_cmd
    assert "--force-with-lease" not in push_cmd
    assert not any(part.startswith("+") for part in push_cmd)
    assert _git(remote, "rev-parse", "refs/heads/main") == remote_head
    assert _git(repo, "rev-parse", "HEAD") == local_head
    assert logs
    assert logs[-1][1].get("event") == "corpus.push" or logs[-1][0][1] == "corpus.push"
    assert logs[-1][1].get("level") == 40 or logs[-1][0][2] == 40


def test_run_livraisons_echec_push_non_fatal_puis_retry(tmp_path: Path):
    mod = _load_livraisons()
    repo, remote = _init_repo(tmp_path)
    head = _add_commit(repo)
    _git(repo, "remote", "set-url", "origin", str(tmp_path / "remote-absent.git"))

    def run_once():
        return mod.run_livraisons(
            repo_dir=tmp_path / "nws-livraisons-absent",
            state_path=tmp_path / "livraisons-state.json",
            corpus_dir=tmp_path / "corpus",
            corpus_repo=repo,
            dedup_db_path=tmp_path / "dedup.sqlite",
            corpus_index_path=tmp_path / "corpus.sqlite",
            write_lock_path=tmp_path / "corpus-write.lock",
            puller=lambda path: {"ok": True},
            importer=lambda *args: {"ok": True},
            labeler=lambda *args: {"ok": True},
            now=NOW,
        )

    first = run_once()
    assert first["ok"] is True
    assert first["push"]["ok"] is False
    assert _git(remote, "rev-parse", "refs/heads/main") != head

    _git(repo, "remote", "set-url", "origin", str(remote))
    second = run_once()
    assert second["ok"] is True
    assert second["push"]["ok"] is True
    assert _git(remote, "rev-parse", "refs/heads/main") == head
    assert _git(repo, "rev-parse", "refs/remotes/origin/main") == head


def test_push_appele_sous_verrou_par_les_trois_entrees(tmp_path: Path, monkeypatch):
    repo, _remote = _init_repo(tmp_path)
    lock_path = tmp_path / "corpus-write.lock"
    calls = []

    def fake_push(repo_dir, *, timeout=120.0):
        probe = write_lock.CorpusWriteLock(lock_path)
        assert probe.acquire(timeout=0.0) is False
        calls.append(Path(repo_dir))
        return {"ok": True, "status": "skipped", "ahead": 0}

    monkeypatch.setattr(collector, "push_corpus_repo", fake_push)

    inbox = tmp_path / "inbox.txt"
    inbox.write_text("https://example.com/a\n", encoding="utf-8")
    summary = collector.collect_urls(
        inbox_path=inbox,
        corpus_dir=tmp_path / "corpus",
        state_path=tmp_path / "state.json",
        errors_path=tmp_path / "errors.jsonl",
        lock_path=tmp_path / "collect.lock",
        write_lock_path=lock_path,
        staging_root=tmp_path / "stage-urls",
        ignore_window=True,
        corpus_repo=repo,
        fetcher=lambda url: {"title": "Article", "content": LONG_TEXT, "channel": "jina"},
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert calls == [repo]
    calls.clear()

    feeds = {
        news_rss.FEEDS["openai"]: [
            {"title": "OpenAI modele", "link": "https://openai.com/a", "summary": LONG_TEXT}
        ]
    }
    summary = feed_collector.collect_feeds(
        feed_state_path=tmp_path / "feed_seen.json",
        corpus_dir=tmp_path / "corpus",
        errors_path=tmp_path / "feed_errors.jsonl",
        lock_path=tmp_path / "collect.lock",
        write_lock_path=lock_path,
        staging_root=tmp_path / "stage-feeds",
        ignore_window=True,
        collection="collect-261222-veille-ia",
        corpus_repo=repo,
        feed_names=["openai"],
        feed_loader=lambda url: feeds[url],
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert calls == [repo]
    calls.clear()

    mod = _load_livraisons()
    summary = mod.run_livraisons(
        repo_dir=tmp_path / "nws-livraisons-absent",
        state_path=tmp_path / "livraisons-state.json",
        corpus_dir=tmp_path / "corpus",
        corpus_repo=repo,
        dedup_db_path=tmp_path / "dedup.sqlite",
        corpus_index_path=tmp_path / "corpus.sqlite",
        write_lock_path=lock_path,
        puller=lambda path: {"ok": True},
        importer=lambda *args: {"ok": True},
        labeler=lambda *args: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert calls == [repo]
