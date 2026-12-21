"""Import des livraisons Muse : sha256, staging, doublons, etat et logs."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import sqlite3
import subprocess
import tarfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NOW = datetime(2026, 12, 21, 8, 30, 0, tzinfo=timezone.utc)

BODY_NEW = (
    "This delivery describes a new enterprise gateway appliance with secure "
    "routing, redundant power supplies, monitoring sensors and automatic "
    "failover for branch offices. It explains deployment steps, cabling "
    "rules, firmware updates and verification commands for administrators "
    "who operate the appliance in production environments every day. " * 2
)
BODY_DUP = (
    "This existing article explains object storage operations, replication "
    "policies, erasure coding and durable backups for production clusters. "
    "It details lifecycle rules, bucket permissions, monitoring metrics and "
    "restore procedures used by storage administrators in data centres. " * 2
)
BODY_OTHER = (
    "This other note covers firewall placement, segmentation rules, virtual "
    "wire pairs and high availability between two network security devices. "
    "It lists maintenance procedures, log retention settings and failover "
    "tests performed by network engineers before putting a site in service. " * 2
)


def _load():
    spec = importlib.util.spec_from_file_location(
        "import_livraisons", ROOT / "scripts" / "import_livraisons.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _chunk(title: str, body: str, slug: str) -> str:
    return (
        "---\n"
        f'id: "livraison-test/demo/{slug}"\n'
        f'title: "{title}"\n'
        'domain: "demo"\n'
        'role: "reference"\n'
        'task: "article"\n'
        'keywords: ["alpha", "beta", "gamma"]\n'
        f'source: "https://example.com/{slug}"\n'
        'source_lines: [1, 12]\n'
        'section: "Demo"\n'
        "---\n\n"
        f"{body}\n"
    )


def _archive(
    folder: Path,
    files: dict[str, str],
    *,
    name: str = "delivery.tar.gz",
    bad_sha: bool = False,
) -> Path:
    path = folder / name
    mode = "w:gz" if name.endswith((".gz", ".tgz")) else "w"
    with tarfile.open(path, mode) as tar:
        for rel, text in files.items():
            payload = text.encode("utf-8")
            info = tarfile.TarInfo(rel)
            info.size = len(payload)
            tar.addfile(info, io.BytesIO(payload))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if bad_sha:
        digest = "0" * 64
    (folder / (name + ".sha256")).write_text(
        f"{digest}  {name}\n", encoding="utf-8"
    )
    return path


def _manifest_delivery(
    folder: Path,
    articles: dict[str, str],
    *,
    bad_sha_for: str | None = None,
    include_report: bool = True,
) -> Path:
    (folder / "articles").mkdir(parents=True, exist_ok=True)
    entries = []
    for rel, text in articles.items():
        target = folder / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if rel == bad_sha_for:
            digest = "0" * 64
        entries.append({
            "chemin": rel,
            "sha256": digest,
            "url_source": f"https://example.com/{Path(rel).stem}",
            "langue": "fr",
        })
    manifest = folder / "manifest.json"
    manifest.write_text(
        json.dumps({"date": "2026-12-21", "articles": entries}, ensure_ascii=False),
        encoding="utf-8",
    )
    if include_report:
        (folder / "rapport-test.md").write_text(
            "# Rapport\n\nNe doit pas être importé.\n", encoding="utf-8"
        )
    return manifest


def _fake_repo(tmp_path: Path, date: str = "20261221") -> tuple[Path, Path]:
    repo = tmp_path / "nws-livraisons"
    folder = repo / "livraisons" / date
    folder.mkdir(parents=True)
    return repo, folder


def _backup_index(tmp_path: Path, bodies: dict[str, str]) -> Path:
    db = tmp_path / "corpus.backup.sqlite"
    conn = sqlite3.connect(str(db))
    conn.execute("CREATE TABLE chunks (path TEXT, corpus TEXT, body TEXT)")
    conn.executemany(
        "INSERT INTO chunks VALUES (?, ?, ?)",
        [
            (path, path.split("/", 1)[0], body)
            for path, body in bodies.items()
        ],
    )
    conn.commit()
    conn.close()
    return db


def _run(mod, repo: Path, tmp_path: Path, backup: Path, **overrides):
    importer_calls = []
    labeler_calls = []
    logs = []

    def importer(stage_dir, collection):
        importer_calls.append((
            collection,
            sorted(
                str(path.relative_to(stage_dir))
                for path in stage_dir.rglob("*.md")
            ),
        ))
        return {"ok": True}

    def labeler(collection):
        labeler_calls.append(collection)
        return {
            "ok": True,
            "labeled": 1,
            "rejected": 0,
            "opencode_weekly_percent": 9.0,
        }

    params = {
        "repo_dir": repo,
        "state_path": tmp_path / "livraisons-state.json",
        "corpus_dir": tmp_path / "corpus",
        "corpus_repo": tmp_path / "corpus-repo",
        "dedup_db_path": tmp_path / "dedup.sqlite",
        "corpus_index_path": backup,
        "puller": lambda path: {"ok": True},
        "importer": importer,
        "labeler": labeler,
        "now": NOW,
    }
    params.update(overrides)
    logs.clear()

    def fake_log(*args, **kwargs):
        logs.append((args, kwargs))

    mod.log_event = fake_log
    summary = mod.run_livraisons(**params)
    return summary, importer_calls, labeler_calls, logs


def test_importe_archive_dedup_collection_label_et_etat(tmp_path: Path):
    mod = _load()
    backup = _backup_index(
        tmp_path,
        {"collect-old/demo/existing.md": BODY_DUP},
    )
    repo, folder = _fake_repo(tmp_path)
    _archive(folder, {
        "demo/new.md": _chunk("Nouvelle fiche", BODY_NEW, "new"),
        "demo/dup.md": _chunk("Doublon", BODY_DUP, "dup"),
    })
    summary, imports, labels, logs = _run(mod, repo, tmp_path, backup)
    assert summary["ok"] is True
    assert summary["imported"] == ["20261221"]
    assert imports == [("livraison-261221", ["demo/new.md"])]
    assert labels == ["livraison-261221"]
    assert len(logs) == 1
    fields = logs[0][1]
    assert fields["status"] == "imported"
    assert fields["folder"] == "20261221"
    assert fields["collection"] == "livraison-261221"
    assert fields["added"] == 1
    assert fields["duplicates"] == 1
    state = json.loads(
        (tmp_path / "livraisons-state.json").read_text(encoding="utf-8")
    )
    entry = state["imported"]["20261221"]
    assert entry["collection"] == "livraison-261221"
    assert entry["added"] == 1
    assert entry["duplicates"] == 1
    assert entry["fr_labels"]["labeled"] == 1
    assert len(entry["archives"]) == 1

    importer_calls = []
    summary2, _, labels2, logs2 = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda stage, name: importer_calls.append(name)
        or {"ok": True},
    )
    assert summary2["ok"] is True
    assert summary2["imported"] == []
    assert summary2["skipped"] == ["20261221"]
    assert importer_calls == []
    assert labels2 == []
    assert logs2 == []


def test_sha256_invalide_aucun_import_ni_etat(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _archive(
        folder,
        {"demo/new.md": _chunk("Nouvelle fiche", BODY_NEW, "new")},
        bad_sha=True,
    )
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert summary["errors"]
    assert "sha256" in summary["errors"][0]["error"].lower()
    assert imports == [] and labels == []
    assert not (tmp_path / "livraisons-state.json").exists()
    assert len(logs) == 1
    assert logs[0][1]["status"] == "error"
    assert "sha256" in logs[0][1]["error"].lower()


def test_dossier_vide_et_git_pull_impossible(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, _folder = _fake_repo(tmp_path)
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert summary["errors"]
    assert "vide" in summary["errors"][0]["error"].lower()
    assert imports == [] and labels == []
    assert len(logs) == 1
    assert logs[0][1]["status"] == "error"

    repo2, folder2 = _fake_repo(tmp_path / "pull")
    _archive(folder2, {"demo/new.md": _chunk("Autre", BODY_OTHER, "other")})
    summary2, imports2, labels2, logs2 = _run(
        mod,
        repo2,
        tmp_path / "pull",
        backup,
        puller=lambda path: {"ok": False, "error": "reseau indisponible"},
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary2["ok"] is False
    assert summary2["pulled"] is False
    assert summary2["imported"] == []
    assert imports2 == [] and labels2 == []
    assert len(logs2) == 1
    assert logs2[0][1]["status"] == "error"
    assert "reseau indisponible" in logs2[0][1]["error"]


def test_chunk_invalide_ou_import_ko_ne_marque_pas_importe(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _archive(folder, {"demo/bad.md": "pas de frontmatter\n"})
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert "frontmatter" in summary["errors"][0]["error"].lower()
    assert imports == [] and labels == []
    assert len(logs) == 1 and logs[0][1]["status"] == "error"

    repo2, folder2 = _fake_repo(tmp_path / "ko")
    _archive(folder2, {"demo/new.md": _chunk("Nouvelle", BODY_NEW, "new")})
    summary2, imports2, labels2, logs2 = _run(
        mod,
        repo2,
        tmp_path / "ko",
        backup,
        importer=lambda stage, name: {"ok": False, "error": "import-collect a echoue"},
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary2["ok"] is False
    assert imports2 == [] and labels2 == []
    assert len(logs2) == 1
    assert logs2[0][1]["status"] == "error"
    assert "import-collect a echoue" in logs2[0][1]["error"]
    assert not (tmp_path / "ko" / "livraisons-state.json").exists()


def test_labeler_en_echec_n_empeche_pas_etat_et_erreur_loguee(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _archive(folder, {"demo/new.md": _chunk("Nouvelle", BODY_NEW, "new")})

    def boom(collection):
        raise RuntimeError("OpenCode indisponible")

    summary, imports, labels, logs = _run(
        mod, repo, tmp_path, backup, labeler=boom
    )
    assert summary["ok"] is True
    assert summary["imported"] == ["20261221"]
    assert imports and labels == []
    state = json.loads(
        (tmp_path / "livraisons-state.json").read_text(encoding="utf-8")
    )
    fr = state["imported"]["20261221"]["fr_labels"]
    assert fr["ok"] is False
    assert "OpenCode indisponible" in fr["error"]
    assert len(logs) == 1
    assert logs[0][1]["status"] == "imported"
    assert logs[0][1]["fr_labels_ok"] is False


def test_state_corrompu_aucun_import(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _archive(folder, {"demo/new.md": _chunk("Nouvelle", BODY_NEW, "new")})
    state_path = tmp_path / "livraisons-state.json"
    state_path.write_text("{pas du json", encoding="utf-8")
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        state_path=state_path,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert summary["imported"] == []
    assert imports == [] and labels == []
    assert len(logs) == 1
    assert logs[0][1]["status"] == "error"


def test_labeler_par_defaut_utilise_le_circuit_auto(tmp_path: Path, monkeypatch):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _archive(folder, {"demo/new.md": _chunk("Nouvelle", BODY_NEW, "new")})
    calls = []
    monkeypatch.setattr(
        mod.collector,
        "_maybe_run_fr_labels_after_import",
        lambda collection: calls.append(collection) or {
            "ok": True, "labeled": 1, "rejected": 0,
            "opencode_weekly_percent": 9.0,
        },
    )
    logs = []
    monkeypatch.setattr(mod, "log_event", lambda *a, **k: logs.append((a, k)))
    summary = mod.run_livraisons(
        repo_dir=repo,
        state_path=tmp_path / "livraisons-state.json",
        corpus_dir=tmp_path / "corpus",
        corpus_repo=tmp_path / "corpus-repo",
        dedup_db_path=tmp_path / "dedup.sqlite",
        corpus_index_path=backup,
        puller=lambda path: {"ok": True},
        importer=lambda stage, name: {"ok": True},
        now=NOW,
    )
    assert summary["ok"] is True
    assert calls == ["livraison-261221"]
    entry = json.loads(
        (tmp_path / "livraisons-state.json").read_text(encoding="utf-8")
    )["imported"]["20261221"]
    assert entry["fr_labels"]["labeled"] == 1
    assert logs[0][1]["status"] == "imported"


def test_importe_format_manifest_articles_sha_et_rapport_ignore(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {"collect-old/demo/existing.md": BODY_DUP})
    repo, folder = _fake_repo(tmp_path)
    _manifest_delivery(folder, {
        "articles/new.md": _chunk("Nouvelle", BODY_NEW, "new"),
        "articles/dup.md": _chunk("Doublon", BODY_DUP, "dup"),
    })
    summary, imports, labels, logs = _run(mod, repo, tmp_path, backup)
    assert summary["ok"] is True
    assert summary["imported"] == ["20261221"]
    assert imports == [("livraison-261221", ["articles/new.md"])]
    assert labels == ["livraison-261221"]
    assert len(logs) == 1
    fields = logs[0][1]
    assert fields["status"] == "imported"
    assert fields["added"] == 1
    assert fields["duplicates"] == 1
    assert fields["format"] == "manifest"
    entry = json.loads(
        (tmp_path / "livraisons-state.json").read_text(encoding="utf-8")
    )["imported"]["20261221"]
    assert entry["format"] == "manifest"
    assert entry["manifest"]["articles"] == 2
    assert entry["added"] == 1
    assert entry["duplicates"] == 1
    assert entry["archives"] == []


def test_dossier_suffixe_accepte_avec_collection_dediee(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path, "20261221-test2")
    _manifest_delivery(folder, {
        "articles/new.md": _chunk("Nouvelle", BODY_NEW, "new"),
    })
    summary, imports, labels, logs = _run(mod, repo, tmp_path, backup)
    assert summary["ok"] is True
    assert summary["imported"] == ["20261221-test2"]
    assert imports == [("livraison-261221-test2", ["articles/new.md"])]
    assert labels == ["livraison-261221-test2"]
    assert len(logs) == 1
    assert logs[0][1]["folder"] == "20261221-test2"
    assert logs[0][1]["collection"] == "livraison-261221-test2"
    state = json.loads(
        (tmp_path / "livraisons-state.json").read_text(encoding="utf-8")
    )
    assert "20261221-test2" in state["imported"]
    assert state["imported"]["20261221-test2"]["collection"] == "livraison-261221-test2"


def test_manifest_sha_article_invalide_rejette_tout_le_dossier(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _manifest_delivery(
        folder,
        {
            "articles/new.md": _chunk("Nouvelle", BODY_NEW, "new"),
            "articles/bad.md": _chunk("Mauvaise", BODY_OTHER, "bad"),
        },
        bad_sha_for="articles/bad.md",
    )
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert "sha256" in summary["errors"][0]["error"].lower()
    assert "articles/bad.md" in summary["errors"][0]["error"]
    assert imports == [] and labels == []
    assert not (tmp_path / "livraisons-state.json").exists()
    assert len(logs) == 1 and logs[0][1]["status"] == "error"


def test_manifest_absent_ou_vide_echoue_sans_import(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    (folder / "articles").mkdir(parents=True)
    (folder / "articles" / "orphelin.md").write_text(
        _chunk("Orphelin", BODY_NEW, "orphelin"), encoding="utf-8"
    )
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert "manifest" in summary["errors"][0]["error"].lower()
    assert imports == [] and labels == []
    assert len(logs) == 1 and logs[0][1]["status"] == "error"

    repo2, folder2 = _fake_repo(tmp_path / "vide")
    _manifest_delivery(folder2, {})
    summary2, imports2, labels2, logs2 = _run(
        mod,
        repo2,
        tmp_path / "vide",
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary2["ok"] is False
    assert "vide" in summary2["errors"][0]["error"].lower()
    assert imports2 == [] and labels2 == []
    assert len(logs2) == 1 and logs2[0][1]["status"] == "error"


def test_archive_refuse_chemin_interdit_et_sha_absent(tmp_path: Path):
    mod = _load()
    backup = _backup_index(tmp_path, {})
    repo, folder = _fake_repo(tmp_path)
    _archive(folder, {"../evil.md": _chunk("Evil", BODY_NEW, "evil")})
    summary, imports, labels, logs = _run(
        mod,
        repo,
        tmp_path,
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary["ok"] is False
    assert "interdit" in summary["errors"][0]["error"].lower()
    assert imports == [] and labels == []
    assert len(logs) == 1 and logs[0][1]["status"] == "error"

    repo2, folder2 = _fake_repo(tmp_path / "nosha")
    archive = _archive(folder2, {"demo/new.md": _chunk("New", BODY_OTHER, "new")})
    (folder2 / (archive.name + ".sha256")).unlink()
    summary2, imports2, labels2, logs2 = _run(
        mod,
        repo2,
        tmp_path / "nosha",
        backup,
        importer=lambda *a: pytest.fail("import interdit"),
        labeler=lambda *a: pytest.fail("etiquetage interdit"),
    )
    assert summary2["ok"] is False
    assert "sha256 absent" in summary2["errors"][0]["error"].lower()
    assert imports2 == [] and labels2 == []
    assert len(logs2) == 1 and logs2[0][1]["status"] == "error"


def test_git_pull_ff_only_dans_depot_local(tmp_path: Path):
    mod = _load()
    remote = tmp_path / "remote.git"
    work = tmp_path / "work"
    clone = tmp_path / "clone"
    subprocess.run(["git", "init", "--bare", "-b", "main", str(remote)], check=True, capture_output=True)
    subprocess.run(["git", "init", str(work)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(work), "config", "user.email", "t@example.com"], check=True)
    subprocess.run(["git", "-C", str(work), "config", "user.name", "Test"], check=True)
    (work / "README.md").write_text("v1\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(work), "add", "."], check=True)
    subprocess.run(["git", "-C", str(work), "commit", "-m", "init"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(work), "branch", "-M", "main"], check=True)
    subprocess.run(["git", "-C", str(work), "remote", "add", "origin", str(remote)], check=True)
    subprocess.run(["git", "-C", str(work), "push", "-u", "origin", "main"], check=True, capture_output=True)
    subprocess.run(["git", "clone", str(remote), str(clone)], check=True, capture_output=True)
    (work / "livraisons" / "20261222").mkdir(parents=True)
    (work / "livraisons" / "20261222" / "note.txt").write_text("ok\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(work), "add", "."], check=True)
    subprocess.run(["git", "-C", str(work), "commit", "-m", "delivery"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(work), "push"], check=True, capture_output=True)
    result = mod._git_pull(clone)
    assert result["ok"] is True
    assert (clone / "livraisons" / "20261222" / "note.txt").is_file()
    missing = mod._git_pull(tmp_path / "absent")
    assert missing["ok"] is False
