"""Tests des scripts CLI collect_urls.py / collect_feeds.py (sans reseau)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_cli_collect_urls_transmet_les_options(tmp_path, monkeypatch, capsys):
    module = _load("collect_urls")
    from sources import collector

    monkeypatch.setattr(collector, "default_paths", lambda: {
        "data_dir": tmp_path,
        "inbox": tmp_path / "inbox.txt",
        "state": tmp_path / "state.json",
        "errors": tmp_path / "errors.jsonl",
        "feed_state": tmp_path / "feed.json",
        "feed_errors": tmp_path / "feed_errors.jsonl",
        "lock": tmp_path / "collect.lock",
        "corpus": tmp_path / "corpus",
        "repo": tmp_path / "repo",
    })
    captured = {}

    def fake_collect(**kwargs):
        captured.update(kwargs)
        return {"ok": True, "added": [], "skipped": [], "errors": []}

    monkeypatch.setattr(collector, "collect_urls", fake_collect)
    inbox = tmp_path / "inbox.txt"
    inbox.write_text("https://example.com/a\n", encoding="utf-8")
    code = module.main([
        "--dry-run", "--force", "--limit", "2", "--collection", "c1", "--push",
        "--ignore-window",
    ])
    assert code == 0
    assert captured["dry_run"] is True
    assert captured["ignore_backoff"] is True
    assert captured["limit"] == 2
    assert captured["collection"] == "c1"
    assert captured["push"] is True
    assert captured["ignore_window"] is True
    assert captured["inbox_path"] == tmp_path / "inbox.txt"
    assert json.loads(capsys.readouterr().out)["ok"] is True


def test_cli_collect_urls_erreur_retourne_code_1(tmp_path, monkeypatch, capsys):
    module = _load("collect_urls")
    from sources import collector

    monkeypatch.setattr(collector, "default_paths", lambda: {
        "inbox": tmp_path / "inbox.txt",
        "state": tmp_path / "state.json",
        "errors": tmp_path / "errors.jsonl",
        "lock": tmp_path / "lock",
        "corpus": tmp_path / "corpus",
        "repo": tmp_path / "repo",
    })

    def broken(**kwargs):
        raise collector.CollectorError("etat corrompu")

    monkeypatch.setattr(collector, "collect_urls", broken)
    assert module.main([]) == 1
    assert "etat corrompu" in capsys.readouterr().out


def test_cli_collect_feeds_transmet_feuilles_et_limites(tmp_path, monkeypatch, capsys):
    module = _load("collect_feeds")
    from sources import collector, feed_collector

    monkeypatch.setattr(collector, "default_paths", lambda: {
        "feed_state": tmp_path / "feed.json",
        "feed_errors": tmp_path / "feed_errors.jsonl",
        "lock": tmp_path / "collect.lock",
        "corpus": tmp_path / "corpus",
        "repo": tmp_path / "repo",
    })
    captured = {}

    def fake_collect(**kwargs):
        captured.update(kwargs)
        return {"ok": True, "added": [], "errors": []}

    monkeypatch.setattr(feed_collector, "collect_feeds", fake_collect)
    code = module.main([
        "--feeds", "openai, techcrunch", "--days", "3", "--limit", "5", "--ignore-window",
    ])
    assert code == 0
    assert captured["feed_names"] == ["openai", "techcrunch"]
    assert captured["days"] == 3
    assert captured["limit"] == 5
    assert captured["ignore_window"] is True
    assert json.loads(capsys.readouterr().out)["ok"] is True
