"""Tests de sources/collector.py (inbox URLs, staging, etat, import — sans reseau)."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

import pytest

from sources import collect_format as fmt
from sources import collector


LONG_A = (
    "Premier article sur l'intelligence artificielle et les modeles open source. "
    "Les equipes publient des benchmarks et des outils chaque semaine. " * 5
)
LONG_B = (
    "Deuxieme article consacre a l'astronomie : les telescopes observent des "
    "exoplanetes lointaines et des galaxies nouvelles. " * 5
)
NOW = datetime(2026, 12, 17, 23, 0, 0, tzinfo=timezone.utc)  # 00:00 Paris, dans la fenetre


def _paths(tmp_path):
    return {
        "inbox_path": tmp_path / "inbox.txt",
        "state_path": tmp_path / "state.json",
        "errors_path": tmp_path / "errors.jsonl",
        "lock_path": tmp_path / "collect.lock",
        "corpus_dir": tmp_path / "corpus",
        "staging_root": tmp_path / "stage",
    }


def test_extract_inbox_urls_texte_et_markdown():
    text = (
        "# Mes URLs\n"
        "- https://example.com/a\n"
        "https://example.com/b?utm_source=x\n"
        "  * https://example.com/a\n"
        "note sans lien\n"
    )
    urls = collector.extract_inbox_urls(text)
    assert urls == [
        "https://example.com/a",
        "https://example.com/b?utm_source=x",
    ]


def test_remove_inbox_urls_supprime_lignes_traitees_et_garde_commentaires():
    text = (
        "# Titre\n"
        "- https://example.com/a\n"
        "- https://example.com/b\n"
        "https://example.com/c\n"
    )
    done = {"https://example.com/a"}
    result = collector.remove_inbox_urls(text, done)
    assert "# Titre" in result
    assert "example.com/a" not in result
    assert "example.com/b" in result
    assert "example.com/c" in result


def test_filelock_empeche_concurrent_puis_libere(tmp_path):
    lock_path = tmp_path / "collect.lock"
    with collector.FileLock(lock_path):
        assert lock_path.exists()
        with pytest.raises(collector.AlreadyRunning):
            with collector.FileLock(lock_path):
                pass
    assert not lock_path.exists()
    with collector.FileLock(lock_path):
        pass


def test_filelock_reprend_un_verrou_obsolete(tmp_path):
    lock_path = tmp_path / "collect.lock"
    lock_path.write_text("vieux", encoding="utf-8")
    os.utime(lock_path, (0, 0))
    with collector.FileLock(lock_path, stale_seconds=1):
        assert lock_path.exists()


def test_staging_ajoute_valide_et_detecte_doublons(tmp_path):
    root = tmp_path / "stage"
    staging = collector.CollectionStaging(root, "collect-261217-urls", now=NOW)
    added = staging.add(
        title="Article IA",
        content=LONG_A,
        source_url="https://example.com/a",
        domain="example-com",
        section="Collecte URLs",
        channel="jina",
    )
    assert added["status"] == "added"
    assert added["path"].endswith(".md")
    target = root / added["path"]
    assert target.is_file()
    text = target.read_text(encoding="utf-8")
    ok, reason = fmt.validate_chunk_markdown(text)
    assert ok, reason
    assert 'fetched_at: "2026-12-17T23:00:00Z"' in text

    dup = staging.add(
        title="Autre titre",
        content=LONG_A,
        source_url="https://example.com/other",
        domain="example-com",
        section="Collecte URLs",
        channel="jina",
    )
    assert dup["status"] == "duplicate"

    near = staging.add(
        title="Article IA",
        content=LONG_A + " Petite difference.",
        source_url="https://example.com/bis",
        domain="example-com",
        section="Collecte URLs",
        channel="jina",
    )
    assert near["status"] == "near_duplicate"

    invalid = staging.add(
        title="Court",
        content="Trop court.",
        source_url="https://example.com/c",
        domain="example-com",
        section="Collecte URLs",
        channel="jina",
    )
    assert invalid["status"] == "invalid"
    assert "court" in invalid["reason"].lower()


def test_staging_detecte_doublon_dans_collection_existante(tmp_path):
    corpus_dir = tmp_path / "corpus"
    existing_dir = corpus_dir / "collect-261216-urls"
    existing_dir.mkdir(parents=True)
    existing_text = fmt.build_chunk_markdown(
        collection="collect-261216-urls",
        title="Article existant",
        content=LONG_A,
        source_url="https://example.com/old",
        channel="jina",
        fetched_at="2026-12-16T10:00:00Z",
        domain="example-com",
        section="Collecte URLs",
        keywords=["article"],
    )
    (existing_dir / "example-com").mkdir()
    (existing_dir / "example-com" / "article-existant.md").write_text(existing_text, encoding="utf-8")

    staging = collector.CollectionStaging(
        tmp_path / "stage",
        "collect-261217-urls",
        existing_collection_dir=existing_dir,
        now=NOW,
    )
    result = staging.add(
        title="Nouveau titre",
        content=LONG_A,
        source_url="https://example.com/new",
        domain="example-com",
        section="Collecte URLs",
        channel="jina",
    )
    assert result["status"] == "duplicate"


def test_collect_urls_dry_run_sans_effet_de_bord(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text(
        "https://example.com/a\nhttps://example.com/b\n", encoding="utf-8"
    )
    calls = []

    def fetcher(url):
        calls.append(url)
        return {
            "url": url,
            "title": "Article IA" if url.endswith("/a") else "Article espace",
            "content": LONG_A if url.endswith("/a") else LONG_B,
            "channel": "jina",
        }

    imported = []
    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        dry_run=True,
        fetcher=fetcher,
        importer=lambda stage, name: imported.append((stage, name)) or {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert summary["dry_run"] is True
    assert summary["imported"] is False
    assert len(summary["added"]) == 2
    assert len(calls) == 2
    assert imported == []
    assert not p["state_path"].exists()
    assert p["inbox_path"].read_text(encoding="utf-8").strip().endswith("/b")
    assert summary["staging_dir"]
    assert list(p["staging_root"].rglob("*.md"))


def test_collect_urls_importe_et_met_a_jour_etat_inbox_erreurs(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text(
        "https://example.com/a\nhttps://example.com/ko\n", encoding="utf-8"
    )

    def fetcher(url):
        if url.endswith("/ko"):
            raise collector.FetchError("site bloque")
        return {
            "url": url,
            "title": "Article IA",
            "content": LONG_A,
            "channel": "native",
        }

    imported = []

    def importer(stage, name):
        imported.append((stage, name, len(list(stage.rglob("*.md")))))
        return {"ok": True}

    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        fetcher=fetcher,
        importer=importer,
        now=NOW,
    )
    assert summary["ok"] is True
    assert summary["imported"] is True
    assert len(summary["added"]) == 1
    assert len(summary["errors"]) == 1
    assert imported and imported[0][1] == "collect-261217-urls"
    assert imported[0][2] == 1
    inbox = p["inbox_path"].read_text(encoding="utf-8")
    assert "example.com/a" not in inbox
    assert "example.com/ko" in inbox
    state = json.loads(p["state_path"].read_text(encoding="utf-8"))
    ok_key = fmt.canonical_url("https://example.com/a")
    ko_key = fmt.canonical_url("https://example.com/ko")
    assert state["urls"][ok_key]["status"] == "ok"
    assert state["urls"][ok_key]["content_hash"]
    assert state["urls"][ko_key]["status"] == "error"
    assert state["urls"][ko_key]["attempts"] == 1
    assert state["urls"][ko_key]["next_retry_at"] > NOW.timestamp()
    error_lines = p["errors_path"].read_text(encoding="utf-8").strip().splitlines()
    assert len(error_lines) == 1
    assert "site bloque" in error_lines[0]

    # Deuxieme run : l'erreur est en backoff, aucun nouvel appel reseau.
    called_again = []

    def fetcher2(url):
        called_again.append(url)
        return {"url": url, "title": "Article IA", "content": LONG_A, "channel": "jina"}

    summary2 = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261217-urls",
        fetcher=fetcher2,
        importer=importer,
        now=NOW,
    )
    assert summary2["added"] == []
    assert called_again == []

    # Mode force (ignore backoff) : nouvelle tentative, succes.
    fixed = []

    def fetcher3(url):
        fixed.append(url)
        return {"url": url, "title": "Article IA", "content": LONG_A, "channel": "jina"}

    summary3 = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage3",
        collection="collect-261218-urls",
        ignore_backoff=True,
        fetcher=fetcher3,
        importer=importer,
        now=NOW,
    )
    assert fixed == ["https://example.com/ko"]
    assert len(summary3["added"]) == 1
    assert p["inbox_path"].read_text(encoding="utf-8").strip() == ""


def test_collect_urls_echec_import_preserve_etat_et_inbox(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text("https://example.com/a\n", encoding="utf-8")
    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        fetcher=lambda url: {
            "url": url, "title": "Article IA", "content": LONG_A, "channel": "jina",
        },
        importer=lambda stage, name: {"ok": False, "error": "docker indisponible"},
        now=NOW,
    )
    assert summary["ok"] is False
    assert "docker" in summary["error"]
    assert not p["state_path"].exists()
    assert "example.com/a" in p["inbox_path"].read_text(encoding="utf-8")


def test_collect_urls_limite_par_run(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text(
        "https://example.com/a\nhttps://example.com/b\nhttps://example.com/c\n",
        encoding="utf-8",
    )
    seen = []

    def fetcher(url):
        seen.append(url)
        title = f"Article {url.rsplit('/', 1)[-1].upper()}"
        content = (f"Contenu unique numero {url[-1]} sur un sujet precis. " * 8)
        return {"url": url, "title": title, "content": content, "channel": "jina"}

    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        limit=1,
        fetcher=fetcher,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert seen == ["https://example.com/a"]
    assert len(summary["added"]) == 1
    inbox = p["inbox_path"].read_text(encoding="utf-8")
    assert "example.com/b" in inbox and "example.com/c" in inbox


def test_collect_urls_verrou_actif_skippe_sans_defaire(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text("https://example.com/a\n", encoding="utf-8")
    with collector.FileLock(p["lock_path"]):
        summary = collector.collect_urls(
            inbox_path=p["inbox_path"],
            corpus_dir=p["corpus_dir"],
            state_path=p["state_path"],
            errors_path=p["errors_path"],
            lock_path=p["lock_path"],
            staging_root=p["staging_root"],
            collection="collect-261217-urls",
            fetcher=lambda url: pytest.fail("fetch ne doit pas etre appele"),
            importer=lambda stage, name: {"ok": True},
            now=NOW,
        )
    assert summary["skipped"] is True
    assert summary["reason"] == "already_running"


def test_collect_urls_url_malformee_isolee_et_autre_traitee(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text("http://[::1\nhttps://example.com/a\n", encoding="utf-8")

    def fetcher(url):
        return {"url": url, "title": "Article IA", "content": LONG_A, "channel": "jina"}

    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        fetcher=fetcher,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert len(summary["added"]) == 1
    assert len(summary["errors"]) == 1
    assert "http://[::1" in summary["errors"][0]["url"]


def test_collect_urls_ligne_multi_urls_se_nettoie_apres_succes(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text(
        "https://example.com/a https://example.com/ko\n", encoding="utf-8"
    )

    def fetcher_first(url):
        if url.endswith("/ko"):
            raise collector.FetchError("temporaire")
        return {"url": url, "title": "Article IA", "content": LONG_A, "channel": "jina"}

    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage1",
        collection="collect-261217-urls",
        fetcher=fetcher_first,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert len(summary["added"]) == 1
    assert "example.com/ko" in p["inbox_path"].read_text(encoding="utf-8")

    def fetcher_second(url):
        return {"url": url, "title": "Astronomie", "content": LONG_B, "channel": "jina"}

    summary2 = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261218-urls",
        ignore_backoff=True,
        fetcher=fetcher_second,
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert len(summary2["added"]) == 1
    assert "example.com" not in p["inbox_path"].read_text(encoding="utf-8")


def test_collect_urls_nettoie_url_deja_traitee_sans_refetch(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text("https://example.com/a\n", encoding="utf-8")
    key = fmt.canonical_url("https://example.com/a")
    p["state_path"].write_text(
        json.dumps({"urls": {key: {"status": "ok", "content_hash": "x"}}}),
        encoding="utf-8",
    )
    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        fetcher=lambda url: pytest.fail("fetch ne doit pas etre appele"),
        importer=lambda stage, name: pytest.fail("import ne doit pas etre appele"),
        now=NOW,
    )
    assert summary["ok"] is True
    assert summary["added"] == []
    assert p["inbox_path"].read_text(encoding="utf-8").strip() == ""


def test_run_import_collect_invoque_le_script_et_push(tmp_path, monkeypatch):
    calls = []

    class _Result:
        returncode = 0
        stdout = "import ok"
        stderr = ""

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return _Result()

    monkeypatch.setattr(collector.subprocess, "run", fake_run)
    staging = tmp_path / "stage"
    staging.mkdir()
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    result = collector.run_import_collect(
        staging,
        "collect-261217-urls",
        corpus_dir=tmp_path / "corpus",
        repo_dir=repo,
        push=True,
    )
    assert result["ok"] is True
    first_cmd, first_kwargs = calls[0]
    assert first_cmd[:2] == ["bash", str(collector.ROOT / "scripts" / "import-collect.sh")]
    assert first_kwargs["env"]["CORPUS_DIR"] == str(tmp_path / "corpus")
    assert first_kwargs["env"]["CORPUS_REPO"] == str(repo)
    assert first_kwargs["env"]["RAG_CONTAINER"] == "websearch-agent"
    assert len(calls) == 2
    assert calls[1][0][:3] == ["git", "-C", str(repo)]
    assert result["push_ok"] is True


def test_run_import_collect_etiquetage_fr_desactive_par_defaut(tmp_path, monkeypatch):
    monkeypatch.delenv("NWS_FR_LABELS_AUTO", raising=False)

    class _Result:
        returncode = 0
        stdout = "import ok"
        stderr = ""

    monkeypatch.setattr(collector.subprocess, "run", lambda cmd, **kwargs: _Result())
    monkeypatch.setattr(
        collector,
        "_auto_fr_labels_after_import",
        lambda collection=None: pytest.fail(
            "l'etiquetage ne doit pas etre appele sans activation"
        ),
    )
    staging = tmp_path / "stage"
    staging.mkdir()
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    result = collector.run_import_collect(
        staging,
        "collect-261217-urls",
        corpus_dir=tmp_path / "corpus",
        repo_dir=repo,
    )
    assert result["ok"] is True
    assert "fr_labels" not in result


def test_run_import_collect_etiquetage_fr_active_et_fail_open(tmp_path, monkeypatch):
    monkeypatch.setenv("NWS_FR_LABELS_AUTO", "1")

    class _Result:
        returncode = 0
        stdout = "import ok"
        stderr = ""

    monkeypatch.setattr(collector.subprocess, "run", lambda cmd, **kwargs: _Result())
    calls = []
    monkeypatch.setattr(
        collector,
        "_auto_fr_labels_after_import",
        lambda collection=None: calls.append(collection) or {"ok": True, "labeled": 2},
    )
    staging = tmp_path / "stage"
    staging.mkdir()
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    result = collector.run_import_collect(
        staging,
        "collect-261217-urls",
        corpus_dir=tmp_path / "corpus",
        repo_dir=repo,
    )
    assert result["ok"] is True
    assert calls == ["collect-261217-urls"]
    assert result["fr_labels"] == {"ok": True, "labeled": 2}

    def boom(collection=None):
        raise RuntimeError("OpenCode indisponible")

    monkeypatch.setattr(collector, "_auto_fr_labels_after_import", boom)
    result2 = collector.run_import_collect(
        staging,
        "collect-261217-urls",
        corpus_dir=tmp_path / "corpus",
        repo_dir=repo,
    )
    assert result2["ok"] is True
    assert result2["fr_labels"]["ok"] is False
    assert "OpenCode indisponible" in result2["fr_labels"]["error"]


def test_run_import_collect_peut_desactiver_etiquetage_fr(tmp_path, monkeypatch):
    monkeypatch.setenv("NWS_FR_LABELS_AUTO", "1")

    class _Result:
        returncode = 0
        stdout = "import ok"
        stderr = ""

    monkeypatch.setattr(collector.subprocess, "run", lambda cmd, **kwargs: _Result())
    monkeypatch.setattr(
        collector,
        "_auto_fr_labels_after_import",
        lambda collection=None: pytest.fail("etiquetage FR ne doit pas etre appele"),
    )
    staging = tmp_path / "stage"
    staging.mkdir()
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    result = collector.run_import_collect(
        staging,
        "collect-261217-urls",
        corpus_dir=tmp_path / "corpus",
        repo_dir=repo,
        trigger_fr_labels=False,
    )
    assert result["ok"] is True
    assert "fr_labels" not in result


def test_collect_urls_hors_fenetre_skip_sans_effet(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text("https://example.com/a\n", encoding="utf-8")
    day_now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)  # 13:00 Paris
    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        fetcher=lambda url: pytest.fail("aucun fetch hors fenetre"),
        importer=lambda stage, name: pytest.fail("aucun import hors fenetre"),
        now=day_now,
    )
    assert summary["ok"] is True
    assert summary["skipped"] is True
    assert summary["reason"] == "hors_fenetre"
    assert p["inbox_path"].read_text(encoding="utf-8") == "https://example.com/a\n"
    assert not p["state_path"].exists()
    assert not p["errors_path"].exists()
    assert not p["staging_root"].exists()


def test_collect_urls_ignore_window_traite_quand_meme(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text("https://example.com/a\n", encoding="utf-8")
    day_now = datetime(2026, 12, 17, 12, 0, 0, tzinfo=timezone.utc)
    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        ignore_window=True,
        fetcher=lambda url: {
            "url": url, "title": "Article IA", "content": LONG_A, "channel": "jina",
        },
        importer=lambda stage, name: {"ok": True},
        now=day_now,
    )
    assert summary.get("skipped") is not True
    assert len(summary["added"]) == 1


def test_collect_urls_lien_bloque_retire_et_passe_au_suivant(tmp_path):
    p = _paths(tmp_path)
    p["inbox_path"].write_text(
        "https://example.com/protege\nhttps://example.com/ok\n", encoding="utf-8"
    )

    def fetcher(url):
        if url.endswith("/protege"):
            raise collector.collect_fetch.BlockedError("page bloquee: captcha")
        return {
            "url": url, "title": "Article IA", "content": LONG_A, "channel": "jina",
        }

    imported = []

    def importer(stage, name):
        imported.append((name, len(list(stage.rglob("*.md")))))
        return {"ok": True}

    summary = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=p["staging_root"],
        collection="collect-261217-urls",
        fetcher=fetcher,
        importer=importer,
        now=NOW,
    )
    assert summary["ok"] is True
    assert len(summary["added"]) == 1
    assert len(summary["blocked"]) == 1
    assert summary["blocked"][0]["url"] == "https://example.com/protege"
    assert imported == [("collect-261217-urls", 1)]
    assert p["inbox_path"].read_text(encoding="utf-8").strip() == ""
    state = json.loads(p["state_path"].read_text(encoding="utf-8"))
    blocked_key = fmt.canonical_url("https://example.com/protege")
    assert state["urls"][blocked_key]["status"] == "blocked"
    assert "captcha" in state["urls"][blocked_key]["reason"]
    lines = p["errors_path"].read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["kind"] == "blocked"
    assert "captcha" in entry["error"]

    # Si l'URL bloquee est re-deposee, elle est retiree sans nouvel appel.
    p["inbox_path"].write_text("https://example.com/protege\n", encoding="utf-8")
    summary2 = collector.collect_urls(
        inbox_path=p["inbox_path"],
        corpus_dir=p["corpus_dir"],
        state_path=p["state_path"],
        errors_path=p["errors_path"],
        lock_path=p["lock_path"],
        staging_root=tmp_path / "stage2",
        collection="collect-261218-urls",
        fetcher=lambda url: pytest.fail("une URL bloquee ne doit pas etre retentee"),
        importer=lambda stage, name: pytest.fail("aucun import attendu"),
        now=NOW,
    )
    assert summary2["added"] == []
    assert p["inbox_path"].read_text(encoding="utf-8").strip() == ""


def test_etat_corrompu_leve_une_erreur_explicite(tmp_path):
    p = _paths(tmp_path)
    p["state_path"].write_text("{pas du json", encoding="utf-8")
    with pytest.raises(collector.CollectorError):
        collector.load_state(p["state_path"])
