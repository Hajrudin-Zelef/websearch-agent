"""Proposition des candidates holdout v4 : exclusion, langue, extraits, negatifs FTS."""

from __future__ import annotations

import importlib.util
import json
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load():
    spec = importlib.util.spec_from_file_location(
        "propose_holdout_v4", ROOT / "scripts" / "propose_holdout_v4.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


EN_BODY = (
    "The configuration is applied to the interface and the values are checked "
    "with the command that is available in the system. This guide explains how "
    "the feature works and what the operator should verify before the change "
    "is saved, because the service will use the new settings for all of the "
    "sessions that are opened after the update. "
)
FR_BODY = (
    "La configuration est appliquee sur l'interface et les valeurs sont "
    "verifiees avec la commande qui est disponible dans le systeme. Ce guide "
    "explique comment la fonction marche et ce que l'operateur doit verifier "
    "avant que le changement soit enregistre pour toutes les sessions. "
)


def _make_db(path: Path) -> None:
    conn = sqlite3.connect(str(path))
    conn.execute(
        "CREATE TABLE chunks (id INTEGER PRIMARY KEY, path TEXT UNIQUE NOT NULL, "
        "corpus TEXT NOT NULL, title TEXT NOT NULL DEFAULT '', "
        "sha256 TEXT NOT NULL DEFAULT '', body TEXT NOT NULL, "
        "body_len INTEGER NOT NULL DEFAULT 0)"
    )
    conn.execute(
        "CREATE TABLE index_runs (id INTEGER PRIMARY KEY, index_hash TEXT, "
        "scoring_version TEXT)"
    )
    conn.execute(
        "INSERT INTO index_runs(id, index_hash, scoring_version) VALUES (1, 'hash123', 'score456')"
    )
    conn.execute("CREATE VIRTUAL TABLE chunks_fts USING fts5(title, body)")
    rows = []
    # 18 fiches EN reparties sur 3 collections.
    for corpus in ("alpha-net", "beta-cloud", "gamma-sec"):
        for i in range(6):
            name = f"{corpus.split('-')[0]}{i}"
            title = f"{name.capitalize()} configuration guide {i}"
            # La premiere phrase-sonde negative existe dans le corpus :
            # le script doit passer a la suivante (hits FTS = 0 exiges).
            body = (EN_BODY * 3) + f"Note: {name} pricing and availability is listed here."
            rows.append((f"{corpus}/{name}.md", corpus, title, body))
    # Fiche deja utilisee par un golden : a exclure meme si elle est EN.
    rows.append(("alpha-net/used.md", "alpha-net", "Used configuration guide", EN_BODY * 3))
    # Fiche FR : a exclure.
    rows.append(("beta-cloud/francais.md", "beta-cloud", "Guide de configuration", FR_BODY * 3))
    # Fiche trop courte et fiche technique underscore : a exclure.
    rows.append(("gamma-sec/short.md", "gamma-sec", "Short note", "The value is set."))
    rows.append(("_subjects/index.md", "_subjects", "Index of the topics", EN_BODY * 3))
    for idx, (path_, corpus, title, body) in enumerate(rows, start=1):
        conn.execute(
            "INSERT INTO chunks(id, path, corpus, title, sha256, body, body_len) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (idx, path_, corpus, title, f"sha{idx}", body, len(body)),
        )
        conn.execute(
            "INSERT INTO chunks_fts(rowid, title, body) VALUES (?, ?, ?)",
            (idx, title, body),
        )
    conn.commit()
    conn.close()


def test_clean_excerpt_markdown_et_plafond_300():
    mod = _load()
    raw = "# Title\n\n**Bold** [link text](https://example.test) and `code`.\n\n" + ("word " * 200)
    excerpt = mod.clean_excerpt(raw, 300)
    assert len(excerpt) == 300
    assert "#" not in excerpt and "**" not in excerpt and "https://" not in excerpt
    assert excerpt.startswith("Title Bold link text and code.")


def test_detection_anglais_vs_francais():
    mod = _load()
    assert mod.is_english("Configuration guide", EN_BODY * 2)
    assert not mod.is_english("Guide de configuration", FR_BODY * 2)


def test_load_used_paths_ignore_commentaires_et_refuse_vide():
    mod = _load()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "used.txt"
        path.write_text("# commentaire\n\nalpha-net/used.md\n./beta-cloud/x.md\n", encoding="utf-8")
        assert mod.load_used_paths(path) == {"alpha-net/used.md", "beta-cloud/x.md"}
        path.write_text("# rien\n\n", encoding="utf-8")
        try:
            mod.load_used_paths(path)
        except ValueError:
            pass
        else:
            raise AssertionError("fichier used-paths vide accepte")
        try:
            mod.load_used_paths(Path(tmp) / "absent.txt")
        except ValueError:
            pass
        else:
            raise AssertionError("fichier used-paths absent accepte")


def test_propose_candidates_exclusions_stratification_et_negatifs_fts():
    mod = _load()
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "corpus-test.sqlite.backup"
        _make_db(db)
        report = mod.propose_candidates(
            db, used_paths={"alpha-net/used.md"}, positives=6, negatives=3, seed=42
        )
        again = mod.propose_candidates(
            db, used_paths={"alpha-net/used.md"}, positives=6, negatives=3, seed=42
        )
    candidates = report["candidates"]
    assert [c["path"] for c in candidates] == [c["path"] for c in again["candidates"]]
    assert report["counts"] == {"positive": 6, "negative": 3, "total": 9}
    paths = [c["path"] for c in candidates]
    assert len(paths) == len(set(paths))
    assert "alpha-net/used.md" not in paths
    assert "beta-cloud/francais.md" not in paths
    assert "gamma-sec/short.md" not in paths
    assert "_subjects/index.md" not in paths
    positives = [c for c in candidates if c["kind"] == "positive"]
    negatives = [c for c in candidates if c["kind"] == "negative"]
    # Stratification : 6 positives sur 3 collections = 2 par collection.
    per_corpus: dict[str, int] = {}
    for cand in positives:
        per_corpus[cand["corpus"]] = per_corpus.get(cand["corpus"], 0) + 1
    assert per_corpus == {"alpha-net": 2, "beta-cloud": 2, "gamma-sec": 2}
    for cand in candidates:
        assert cand["title"]
        assert 0 < len(cand["excerpt_300"]) <= 300
        assert cand["lang"]["en_hits"] > cand["lang"]["fr_hits"]
    for cand in negatives:
        probe = cand["negative_probe"]
        assert probe["phrase_hits"] == 0
        assert probe["phrase"]
        # La 1re sonde existe dans la fixture : elle ne doit pas etre retenue.
        assert not probe["phrase"].endswith("pricing and availability")
    assert report["index_identity"] == {"index_hash": "hash123", "scoring_version": "score456"}


def test_chemins_par_defaut_sortie_suivie_par_git_entree_operator():
    mod = _load()
    # Sortie dans un dossier suivi par git : aucun git add -f sur .operator/.
    assert mod.DEFAULT_OUT == ROOT / "eval" / "rag-fr-labels" / "holdout-v4-candidates.json"
    # L'entree reste lue sur le serveur, jamais publiee.
    assert mod.DEFAULT_USED_PATHS == ROOT / ".operator" / "golden-used-paths.txt"
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert not any(
        line.strip().rstrip("/") in ("eval", "eval/rag-fr-labels")
        for line in gitignore.splitlines()
    )


def test_main_refuse_base_prod_et_ecrit_le_rapport():
    mod = _load()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db = tmp_path / "corpus-test.sqlite.backup"
        _make_db(db)
        used = tmp_path / "golden-used-paths.txt"
        used.write_text("alpha-net/used.md\n", encoding="utf-8")
        out = tmp_path / "eval" / "rag-fr-labels" / "holdout-v4-candidates.json"
        # Base de prod : refusee, aucun rapport ecrit.
        rc = mod.main([
            "--db", str(tmp_path / "corpus.sqlite"),
            "--used-paths", str(used), "--out", str(out),
            "--positives", "6", "--negatives", "3",
        ])
        assert rc == 2
        assert not out.exists()
        rc = mod.main([
            "--db", str(db), "--used-paths", str(used), "--out", str(out),
            "--positives", "6", "--negatives", "3", "--seed", "42",
        ])
        assert rc == 0
        report = json.loads(out.read_text(encoding="utf-8"))
        assert report["counts"]["total"] == 9
        assert report["used_paths_count"] == 1
        assert any("valide" in rule for rule in report["question_rules"])


def test_remplacantes_graine_suivante_exclusions_et_sortie_dediee():
    mod = _load()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db = tmp_path / "corpus-test.sqlite.backup"
        _make_db(db)
        used = tmp_path / "golden-used-paths.txt"
        used.write_text("alpha-net/used.md\n", encoding="utf-8")
        # Candidates deja tirees (retenues + rejetees) : toutes exclues du retirage.
        previous = tmp_path / "eval" / "rag-fr-labels" / "holdout-v4-candidates.json"
        previous.parent.mkdir(parents=True)
        previous_paths = ["alpha-net/alpha0.md", "beta-cloud/beta0.md", "gamma-sec/gamma0.md"]
        previous.write_text(
            json.dumps({"candidates": [{"path": p} for p in previous_paths]}),
            encoding="utf-8",
        )
        assert mod.load_candidate_paths(previous) == set(previous_paths)
        try:
            mod.load_candidate_paths(tmp_path / "absent.json")
        except ValueError:
            pass
        else:
            raise AssertionError("fichier candidates absent accepte")
        # ROOT redirige : les chemins par defaut du mode remplacantes sont testes
        # sans ecrire dans le vrai depot.
        mod.ROOT = tmp_path
        rc = mod.main([
            "--db", str(db), "--used-paths", str(used),
            "--exclude-candidates", str(previous),
            "--replacement-positives", "2", "--replacement-negatives", "1",
        ])
        assert rc == 0
        out = tmp_path / "eval" / "rag-fr-labels" / "holdout-v4-replacements.json"
        report = json.loads(out.read_text(encoding="utf-8"))
        assert report["counts"] == {"positive": 2, "negative": 1, "total": 3}
        # Graine suivante par defaut, memes filtres et exclusions cumulees.
        assert report["seed"] == mod.DEFAULT_SEED + 1
        assert report["used_paths_count"] == 1 + len(previous_paths)
        paths = [cand["path"] for cand in report["candidates"]]
        assert not set(paths) & set(previous_paths)
        assert "alpha-net/used.md" not in paths
