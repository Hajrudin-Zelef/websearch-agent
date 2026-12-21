"""Propose les fiches EN candidates du holdout v4 (45 positives + 15 negatives).

Usage (agent local, sur le serveur) :
  cp data/corpus.sqlite data/corpus.sqlite.backup
  python scripts/propose_holdout_v4.py

Lit une copie .backup de l'index en lecture seule (jamais la base de prod),
exclut les chemins deja utilises par les golden v1/v2/v3
(.operator/golden-used-paths.txt, un chemin relatif par ligne), ne retient
que des fiches detectees anglaises, stratifie par collection, et ecrit
eval/rag-fr-labels/holdout-v4-candidates.json (dossier suivi par git,
retour par commit ordinaire ; jamais de git add -f sur .operator/) :
pour chaque candidate le titre et les 300 premiers caracteres du corps
nettoye.

Les 15 negatives sont des fiches-ancres in-domaine : pour chacune, une
phrase-sonde (terme saillant du titre + aspect plausible) est verifiee
absente du corpus par une requete de phrase FTS5 (0 hit exige). La question
negative finale sera re-verifiee par la meme methode avant le hash, puis
par eval_rag.py (cas `invalid` si la phrase renvoie un hit).

Selection deterministe a graine fixee : meme index + meme graine = memes
candidates, dans le meme ordre.

Remplacantes (candidates inexploitables, decidees avant le hash) :
  python scripts/propose_holdout_v4.py --replacement-positives N --replacement-negatives M
Graine suivante par defaut (graine initiale + 1), memes filtres, memes
exclusions plus toutes les candidates deja tirees (retenues et rejetees,
lues dans eval/rag-fr-labels/holdout-v4-candidates.json), sortie dans
eval/rag-fr-labels/holdout-v4-replacements.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "corpus.sqlite.backup"
DEFAULT_USED_PATHS = ROOT / ".operator" / "golden-used-paths.txt"
DEFAULT_OUT = ROOT / "eval" / "rag-fr-labels" / "holdout-v4-candidates.json"
DEFAULT_REPLACEMENTS_OUT = ROOT / "eval" / "rag-fr-labels" / "holdout-v4-replacements.json"
DEFAULT_SEED = 20261221
EXCERPT_CHARS = 300
MIN_CLEAN_BODY_CHARS = 500

# Aspects plausibles d'une question in-domaine sans reponse dans la fiche.
# La sonde retenue est la premiere dont la phrase FTS renvoie 0 hit.
NEGATIVE_ASPECTS = (
    "pricing and availability",
    "release date and price",
    "warranty and support terms",
    "official resale value",
)

QUESTION_RULES = [
    "Questions redigees comme un utilisateur FR reel, a partir du contenu de la fiche.",
    "Jamais une traduction ou une reformulation directe du titre.",
    "Au maximum 1 nom propre ou produit repris du titre par question.",
    "Pour chaque question, indiquer en une ligne quel passage de la fiche y repond "
    "(pour les negatives : quel aspect est absent, sonde FTS a l'appui).",
    "Hajrudin valide les 60 questions avant le hash qui les fige.",
    "Ne jamais consulter les resultats du holdout v4 pendant les reglages : ouvert = brule.",
]

_EN_STOPWORDS = frozenset(
    "the and for with that this from are was were has have had not but all can "
    "will would should into than then when where which while about after before "
    "between through during each other more most such only also over under "
    "how what why who its it is in on of to a an as at by be or if so no do does".split()
)
_FR_STOPWORDS = frozenset(
    "le la les de des du un une en et ou est sont dans sur avec sans pour par "
    "qui que quoi dont ce cette ces leur leurs aux au il elle nous vous ils "
    "elles pas plus tres aussi comme mais donc alors quand comment pourquoi "
    "quel quelle quels quelles combien entre apres avant pendant chaque autre".split()
)
_WORD = re.compile(r"[a-z][a-z0-9+-]*")
_TITLE_STOP = _EN_STOPWORDS | _FR_STOPWORDS | {"guide", "overview", "introduction"}


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", (text or "").lower())
    return "".join(ch for ch in text if unicodedata.category(ch) != "Mn")


def clean_excerpt(body: str, limit: int = EXCERPT_CHARS) -> str:
    """Corps nettoye (Markdown retire, espaces normalises), tronque a `limit`."""
    value = re.sub(r"^\s{0,3}#{1,6}\s*", "", body or "", flags=re.MULTILINE)
    value = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", value)
    value = re.sub(r"(\*\*|__|`)", "", value)
    value = re.sub(r"^\s*[-*+]\s+", "", value, flags=re.MULTILINE)
    value = re.sub(r"\s+", " ", value).strip()
    return value[:limit]


def language_scores(title: str, body: str) -> dict[str, int]:
    """Comptages de mots-outils EN/FR sur le titre et le debut du corps."""
    tokens = _WORD.findall(_normalize(f"{title}\n{(body or '')[:4000]}"))
    return {
        "en_hits": sum(1 for tok in tokens if tok in _EN_STOPWORDS),
        "fr_hits": sum(1 for tok in tokens if tok in _FR_STOPWORDS),
    }


def is_english(title: str, body: str) -> bool:
    scores = language_scores(title, body)
    en, fr = scores["en_hits"], scores["fr_hits"]
    return en >= 10 and en >= 3 * max(fr, 1)


def load_used_paths(path: Path) -> set[str]:
    """Chemins deja utilises par les golden v1/v2/v3 (un par ligne).

    Refuse un fichier absent ou vide : sans cette liste, le holdout v4
    risquerait de reutiliser une fiche deja vue pendant les reglages.
    """
    if not path.is_file():
        raise ValueError(
            f"fichier des chemins deja utilises introuvable : {path} "
            "(etape 0 : .operator/golden-used-paths.txt sur le serveur)"
        )
    used: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        entry = line.strip()
        if not entry or entry.startswith("#"):
            continue
        if entry.startswith("./"):
            entry = entry[2:]
        used.add(entry)
    if not used:
        raise ValueError(f"fichier des chemins deja utilises vide : {path}")
    return used


def load_candidate_paths(path: Path) -> set[str]:
    """Chemins des candidates deja tirees, a exclure d'un retirage.

    Refuse un fichier absent, illisible ou sans candidate : sans cette
    liste, une remplacante pourrait re-tirer une fiche deja retenue ou
    deja rejetee comme inexploitable.
    """
    if not path.is_file():
        raise ValueError(f"fichier des candidates deja tirees introuvable : {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"fichier des candidates illisible : {path} ({exc})") from exc
    candidates = data.get("candidates") if isinstance(data, dict) else None
    if not isinstance(candidates, list):
        raise ValueError(f"fichier des candidates sans liste 'candidates' : {path}")
    paths = {
        str(cand["path"]).strip()
        for cand in candidates
        if isinstance(cand, dict) and str(cand.get("path") or "").strip()
    }
    if not paths:
        raise ValueError(f"fichier des candidates sans aucun chemin : {path}")
    return paths


def _salient_title_term(title: str) -> str:
    for tok in _WORD.findall(_normalize(title)):
        if len(tok) >= 3 and tok not in _TITLE_STOP:
            return tok
    return ""


def _phrase_hits(conn: sqlite3.Connection, phrase: str) -> int:
    normalized = _normalize(phrase).replace('"', " ").strip()
    if not normalized:
        return 0
    row = conn.execute(
        "SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH ?",
        ('"%s"' % normalized,),
    ).fetchone()
    return int(row[0]) if row else 0


def _negative_probe(conn: sqlite3.Connection, title: str) -> dict[str, Any] | None:
    """Premiere phrase-sonde in-domaine absente du corpus (0 hit FTS), sinon None."""
    term = _salient_title_term(title)
    if not term:
        return None
    for aspect in NEGATIVE_ASPECTS:
        phrase = f"{term} {aspect}"
        hits = _phrase_hits(conn, phrase)
        if hits == 0:
            return {"phrase": phrase, "phrase_hits": 0}
    return None


def _eligible_rows(
    conn: sqlite3.Connection, used_paths: set[str], seed: int
) -> list[dict[str, Any]]:
    rows = conn.execute(
        "SELECT path, corpus, title, sha256, body, body_len FROM chunks"
    ).fetchall()
    eligible: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for path, corpus, title, sha256, body, body_len in rows:
        path = str(path or "")
        corpus = str(corpus or "")
        title = str(title or "").strip()
        body = str(body or "")
        if path in used_paths or not path.endswith(".md"):
            continue
        if corpus.startswith("_") or Path(path).name.startswith(("_", ".")):
            continue
        if not title:
            continue
        title_key = _normalize(title)
        if title_key in seen_titles:
            continue
        cleaned = clean_excerpt(body, limit=max(len(body), 1))
        if len(cleaned) < MIN_CLEAN_BODY_CHARS:
            continue
        if not is_english(title, body):
            continue
        seen_titles.add(title_key)
        eligible.append({
            "path": path,
            "corpus": corpus,
            "title": title,
            "sha256": str(sha256 or ""),
            "body_len": int(body_len or len(body)),
            "excerpt_300": cleaned[:EXCERPT_CHARS],
            "lang": language_scores(title, body),
            "_order": hashlib.sha256(f"{seed}:{path}".encode("utf-8")).hexdigest(),
        })
    eligible.sort(key=lambda row: row["_order"])
    return eligible


def _stratified(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Round-robin par collection : aucune collection ne monopolise la liste."""
    by_corpus: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_corpus.setdefault(row["corpus"], []).append(row)
    ordered: list[dict[str, Any]] = []
    corpora = sorted(by_corpus)
    index = 0
    while len(ordered) < len(rows):
        progressed = False
        for corpus in corpora:
            bucket = by_corpus[corpus]
            if index < len(bucket):
                ordered.append(bucket[index])
                progressed = True
        if not progressed:
            break
        index += 1
    return ordered


def _index_identity(conn: sqlite3.Connection) -> dict[str, Any]:
    try:
        row = conn.execute(
            "SELECT index_hash, scoring_version FROM index_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
    except sqlite3.Error as exc:
        return {"error": f"index_runs illisible : {exc}"}
    if not row:
        return {}
    return {"index_hash": str(row[0] or ""), "scoring_version": str(row[1] or "")}


def propose_candidates(
    db_path: Path,
    *,
    used_paths: set[str],
    positives: int = 45,
    negatives: int = 15,
    seed: int = DEFAULT_SEED,
) -> dict[str, Any]:
    """Selectionne les candidates depuis une copie .backup ouverte en lecture seule."""
    if positives < 0 or negatives < 0 or positives + negatives == 0:
        raise ValueError("positives/negatives doivent etre >= 0 et non tous nuls")
    if not db_path.is_file():
        raise ValueError(f"copie .backup introuvable : {db_path}")
    conn = sqlite3.connect(f"file:{quote(str(db_path))}?mode=ro", uri=True)
    try:
        pool = _stratified(_eligible_rows(conn, used_paths, seed))
        if len(pool) < positives + negatives:
            raise ValueError(
                f"fiches EN eligibles insuffisantes : {len(pool)} "
                f"pour {positives}+{negatives} demandees"
            )
        candidates: list[dict[str, Any]] = []
        for row in pool[:positives]:
            candidates.append({**row, "kind": "positive", "negative_probe": None})
        for row in pool[positives:]:
            if len(candidates) >= positives + negatives:
                break
            probe = _negative_probe(conn, row["title"])
            if probe is None:
                continue
            candidates.append({**row, "kind": "negative", "negative_probe": probe})
        found_negatives = sum(1 for cand in candidates if cand["kind"] == "negative")
        if found_negatives < negatives:
            raise ValueError(
                f"negatives verifiees par phrase FTS insuffisantes : "
                f"{found_negatives}/{negatives}"
            )
        identity = _index_identity(conn)
    except sqlite3.Error as exc:
        raise ValueError(f"lecture de la copie .backup impossible : {exc}") from exc
    finally:
        conn.close()
    for rank, cand in enumerate(candidates, start=1):
        cand["rank"] = rank
        cand.pop("_order", None)
    by_corpus = Counter(cand["corpus"] for cand in candidates)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seed": seed,
        "db_file": db_path.name,
        "index_identity": identity,
        "used_paths_count": len(used_paths),
        "counts": {
            "positive": positives,
            "negative": negatives,
            "total": positives + negatives,
        },
        "by_corpus": dict(sorted(by_corpus.items())),
        "question_rules": QUESTION_RULES,
        "candidates": candidates,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Propose les fiches EN candidates du holdout v4"
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB,
                        help="copie .backup de l'index (jamais data/corpus.sqlite)")
    parser.add_argument("--used-paths", type=Path, default=DEFAULT_USED_PATHS)
    parser.add_argument("--out", type=Path, default=None,
                        help="defaut : candidates, ou replacements en mode remplacantes")
    parser.add_argument("--positives", type=int, default=45)
    parser.add_argument("--negatives", type=int, default=15)
    parser.add_argument("--seed", type=int, default=None,
                        help="defaut : graine initiale, ou graine suivante en mode remplacantes")
    parser.add_argument("--replacement-positives", type=int, default=0,
                        help="tirer N positives remplacantes (candidates inexploitables)")
    parser.add_argument("--replacement-negatives", type=int, default=0,
                        help="tirer N negatives remplacantes (candidates inexploitables)")
    parser.add_argument("--exclude-candidates", type=Path, default=None,
                        help="candidates deja tirees a exclure du retirage "
                             "(defaut : eval/rag-fr-labels/holdout-v4-candidates.json)")
    args = parser.parse_args(argv)
    replacements = args.replacement_positives > 0 or args.replacement_negatives > 0
    if args.replacement_positives < 0 or args.replacement_negatives < 0:
        print("Erreur : --replacement-positives/--replacement-negatives doivent etre >= 0.",
              file=sys.stderr)
        return 2
    positives = args.replacement_positives if replacements else args.positives
    negatives = args.replacement_negatives if replacements else args.negatives
    seed = args.seed if args.seed is not None else (
        DEFAULT_SEED + 1 if replacements else DEFAULT_SEED
    )
    out = args.out if args.out is not None else (
        ROOT / "eval" / "rag-fr-labels" / "holdout-v4-replacements.json"
        if replacements else DEFAULT_OUT
    )
    if ".backup" not in args.db.name:
        print(
            f"Erreur : --db doit pointer sur une copie .backup, pas sur {args.db} "
            "(evaluations interdites sur la base de prod).",
            file=sys.stderr,
        )
        return 2
    try:
        used_paths = load_used_paths(args.used_paths)
        if replacements:
            exclude = args.exclude_candidates or (
                ROOT / "eval" / "rag-fr-labels" / "holdout-v4-candidates.json"
            )
            used_paths = used_paths | load_candidate_paths(exclude)
        report = propose_candidates(
            args.db,
            used_paths=used_paths,
            positives=positives,
            negatives=negatives,
            seed=seed,
        )
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out)
    counts = report["counts"]
    print(
        f"candidates: {counts['positive']} positives + {counts['negative']} negatives "
        f"= {counts['total']} ; collections: {len(report['by_corpus'])} ; "
        f"chemins exclus: {report['used_paths_count']} ; ecrit: {out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
