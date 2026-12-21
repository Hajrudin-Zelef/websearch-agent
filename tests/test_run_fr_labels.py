"""Pilote etiquettes FR : client OpenCode Go (faux transport), runner, rapport."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
from pathlib import Path

from sources import fr_labeling as fl

ROOT = Path(__file__).resolve().parent.parent
EN = (
    "The controller manages the access points and the switches for the whole "
    "site and shows the clients that are connected on each port of the "
    "network. It can update the firmware of every device from a single page "
    "and the settings are saved on the controller itself for the admins."
)
FR = (
    "Le controleur gere les points d'acces et les commutateurs du site et "
    "affiche les clients connectes sur chaque port du reseau local. Il peut "
    "mettre a jour le micrologiciel de tous les equipements depuis une page."
)
LABEL = {
    "title_fr": "UniFi Network : gérer les points d'accès",
    "keywords_fr": ["UniFi Network", "points d'accès", "commutateurs",
                    "micrologiciel", "clients connectés"],
    "summary_fr": (
        "Le contrôleur UniFi Network gère les points d'accès et les "
        "commutateurs du site. Il affiche les clients connectés sur "
        "chaque port du réseau local."
    ),
}


def _load():
    spec = importlib.util.spec_from_file_location(
        "run_fr_labels", ROOT / "scripts" / "run_fr_labels.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_exclude_holdout_parametre_explicite():
    rows = [{"path": "a/h.md", "title": "UniFi Network", "body": EN}]
    assert fl.select_candidates(rows, {"a/h.md"}, exclude_holdout=True) == []
    # Rollout : les fiches du holdout sont etiquetees comme les autres.
    assert len(fl.select_candidates(rows, {"a/h.md"}, exclude_holdout=False)) == 1


def _ok_response():
    return 200, {
        "choices": [{"message": {"content": json.dumps(LABEL, ensure_ascii=False)}}],
        "usage": {"prompt_tokens": 1000, "completion_tokens": 100, "cost": 0.0004},
    }


def test_client_retry_429_puis_succes():
    mod = _load()
    calls = []

    def transport(url, headers, payload, timeout):
        calls.append(payload["model"])
        assert "opencode.ai" in url
        assert headers["Authorization"].startswith("Bearer ")
        assert payload["temperature"] == 0
        if len(calls) < 3:
            return 429, {"error": "rate limited"}
        return _ok_response()

    client = mod.OpenCodeGoClient(api_key="test", transport=transport,
                                  sleep=lambda s: None, jitter=lambda: 0.0)
    result = client.call({"system": "s", "user": "u", "temperature": 0})
    assert calls == ["deepseek-v4.1-flash"] * 3
    assert result.model == "deepseek-v4.1-flash"
    assert result.errors == {"429": 2}
    assert result.cost_usd == 0.0004
    assert json.loads(result.content)["title_fr"].startswith("UniFi")


def test_client_404_bascule_immediate_repli():
    mod = _load()
    calls = []

    def transport(url, headers, payload, timeout):
        calls.append(payload["model"])
        if payload["model"] == "deepseek-v4.1-flash":
            return 404, {"error": "model not found"}
        return _ok_response()

    client = mod.OpenCodeGoClient(api_key="test", transport=transport,
                                  sleep=lambda s: None, jitter=lambda: 0.0)
    result = client.call({"system": "s", "user": "u", "temperature": 0})
    assert calls == ["deepseek-v4.1-flash", "gpt-6-luna"]
    assert result.model == "gpt-6-luna"
    assert result.errors == {"404": 1}


def _make_db(path: Path) -> None:
    conn = sqlite3.connect(path)
    conn.execute(
        "CREATE TABLE chunks (path TEXT, corpus TEXT, title TEXT, body TEXT, "
        "sha256 TEXT)"
    )
    rows = []
    for i in range(6):
        rows.append((f"collect-a/f{i}.md", "collect-a", "UniFi Network guide",
                     EN, f"sha-a{i}"))
        rows.append((f"collect-b/f{i}.md", "collect-b", "UniFi Network guide",
                     EN, f"sha-b{i}"))
    rows.append(("collect-a/fr.md", "collect-a", "Guide", FR, "sha-fr"))
    rows.append(("collect-a/holdout.md", "collect-a", "UniFi Network guide",
                 EN, "sha-h"))
    conn.executemany("INSERT INTO chunks VALUES (?, ?, ?, ?, ?)", rows)
    conn.commit()
    conn.close()


def test_runner_dry_run_checkpoint_rapport_et_reprise(tmp_path):
    mod = _load()
    db = tmp_path / "corpus.backup.sqlite"
    _make_db(db)
    holdout = tmp_path / "holdout-v4.json"
    holdout.write_text(json.dumps({"questions": [
        {"expected_paths": ["collect-a/holdout.md"], "acceptable_paths": []}
    ]}), encoding="utf-8")
    out = tmp_path / "fr-labels"
    report_path = tmp_path / "pilot-report.json"
    review_path = tmp_path / "pilot-review.md"

    dry = mod.run_pilot(
        db=db, sample=4, concurrency=2, out_dir=out, holdout_path=holdout,
        report_path=report_path, review_path=review_path, dry_run=True,
        client=None,
    )
    assert dry["dry_run"] is True
    assert dry["selection"]["total_fiches"] == 14
    assert dry["selection"]["excluded_language"] == 1
    assert dry["selection"]["excluded_holdout"] == 1
    assert dry["selection"]["en_selected"] == 12
    assert dry["selection"]["sampled"] == 4
    assert not out.exists()

    calls = {"n": 0}

    class FakeClient:
        def call(self, prompt):
            calls["n"] += 1
            return mod.CallResult(
                content=json.dumps(LABEL, ensure_ascii=False),
                model="deepseek-v4.1-flash", latency_ms=10.0,
                prompt_tokens=1000, completion_tokens=100,
                cost_usd=0.0004, errors={},
            )

    report = mod.run_pilot(
        db=db, sample=4, concurrency=2, out_dir=out, holdout_path=holdout,
        report_path=report_path, review_path=review_path, dry_run=False,
        client=FakeClient(),
    )
    assert calls["n"] == 4
    assert report["valid_json_rate"] == 1.0
    assert report["format_rate"] == 1.0
    assert report["cost_total_usd"] == 0.0016
    assert report["cost_per_fiche_usd"] == 0.0004
    assert report["latency_ms_p50"] == 10.0
    checkpoint = out / "checkpoint.jsonl"
    assert len(checkpoint.read_text(encoding="utf-8").splitlines()) == 4
    assert json.loads(report_path.read_text(encoding="utf-8"))["sampled"] == 4
    review = review_path.read_text(encoding="utf-8")
    assert "UniFi Network guide" in review
    assert "points d'accès" in review

    # Reprise : checkpoint complet, aucun nouvel appel.
    again = mod.run_pilot(
        db=db, sample=4, concurrency=2, out_dir=out, holdout_path=holdout,
        report_path=report_path, review_path=review_path, dry_run=False,
        client=FakeClient(),
    )
    assert calls["n"] == 4
    assert again["resumed_from_checkpoint"] == 4


def test_runner_refuse_base_sans_backup(tmp_path):
    mod = _load()
    db = tmp_path / "corpus.sqlite"
    _make_db(db)
    try:
        mod.run_pilot(db=db, sample=1, concurrency=1, out_dir=tmp_path / "o",
                      holdout_path=tmp_path / "h.json",
                      report_path=tmp_path / "r.json",
                      review_path=tmp_path / "r.md", dry_run=True, client=None)
    except ValueError as exc:
        assert ".backup" in str(exc)
    else:
        raise AssertionError("base sans .backup refusee")


def test_rejets_conserves_hors_checkpoint_et_exportables(tmp_path):
    mod = _load()
    db = tmp_path / "corpus.backup.sqlite"
    _make_db(db)
    holdout = tmp_path / "holdout-v4.json"
    holdout.write_text('{"questions": []}', encoding="utf-8")
    out = tmp_path / "fr-labels"
    bad = dict(LABEL)
    bad["keywords_fr"] = ["réseau", "points d'accès", "commutateurs",
                          "micrologiciel", "clients connectés"]
    calls = {"n": 0}

    class BadClient:
        def call(self, prompt):
            calls["n"] += 1
            return mod.CallResult(
                content=json.dumps(bad, ensure_ascii=False),
                model="deepseek-v4.1-flash", latency_ms=5.0,
                cost_usd=0.0004, errors={},
            )

    kwargs = dict(db=db, sample=2, concurrency=1, out_dir=out,
                  holdout_path=holdout, report_path=tmp_path / "r.json",
                  review_path=tmp_path / "r.md", dry_run=False,
                  client=BadClient())
    report = mod.run_pilot(**kwargs)
    assert report["format_rate"] == 0.0
    rejects = [json.loads(line) for line in
               (out / "rejects.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rejects) == 2
    first = rejects[0]
    assert first["title_en"] == "UniFi Network guide"
    assert first["excerpt_300"]
    assert first["parsed_output"]["keywords_fr"][0] == "réseau"
    assert "réseau" in first["raw_output"]
    assert any("vague" in reason for reason in first["reject_reasons"])
    checkpoint = out / "checkpoint.jsonl"
    assert not checkpoint.read_text(encoding="utf-8").strip()

    # Rejetees hors checkpoint : redemandees au prochain run.
    mod.run_pilot(**kwargs)
    assert calls["n"] == 4

    dest = tmp_path / "pilot-rejects.md"
    exported = mod.export_rejects(out, dest, 1, seed=42)
    assert exported == 1
    text = dest.read_text(encoding="utf-8")
    assert "UniFi Network guide" in text
    assert "vague" in text
    assert "réseau" in text
