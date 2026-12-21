"""Evalue le golden set RAG (recall@k, quality) par groupe calibration/holdout/volatile.

Usage :
  python scripts/eval_rag.py [--golden tests/fixtures/rag_golden.json] [--limit 5] [--json]

Chaque negatif (`expected_none`) est verifie par une requete de phrase FTS :
s'il renvoie > 0 hit, le cas est marque `invalid` et exclu des metriques
(il n'est jamais compte comme faux positif quality).

Le rapport inclut l'identite de l'index (indexRunId, indexHash, scoringVersion)
afin de rattacher chaque mesure a un etat precis du corpus.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
DEFAULT_GOLDEN = ROOT / "tests" / "fixtures" / "rag_golden.json"
WARMUP_QUERY = "__warmup__"
HOLDOUT_V4_NAME = "holdout-v4.json"


def verify_holdout_v4_integrity(golden_path: Path) -> None:
    """Refuse tout lancement du holdout v4 fige si son SHA-256 diverge.

    Ne s'applique qu'au fichier nomme holdout-v4.json : le sidecar
    holdout-v4.sha256 voisin doit exister et contenir l'empreinte exacte
    des octets du fichier. Sinon ValueError, avant toute recherche.
    """
    if golden_path.name != HOLDOUT_V4_NAME:
        return
    sidecar = golden_path.with_name("holdout-v4.sha256")
    if not sidecar.is_file():
        raise ValueError(
            "refus: holdout-v4.sha256 introuvable a cote du holdout v4 fige"
        )
    tokens = sidecar.read_text(encoding="utf-8").split()
    expected = tokens[0].lower() if tokens else ""
    actual = hashlib.sha256(golden_path.read_bytes()).hexdigest()
    if len(expected) != 64 or actual != expected:
        raise ValueError(
            "refus: SHA-256 du holdout v4 different de holdout-v4.sha256 "
            f"(attendu {expected[:12]}..., obtenu {actual[:12]}...) : "
            "fichier modifie depuis le gel, lancement interdit"
        )


def load_cases(golden_path: Path) -> list[dict[str, Any]]:
    """Charge les cas apres controle d'integrite du holdout v4 fige.

    Accepte le format liste (golden) et le format objet du holdout v4
    (cle "questions").
    """
    verify_holdout_v4_integrity(golden_path)
    data = json.loads(golden_path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("questions")
    if not isinstance(data, list):
        raise ValueError(f"format de cas inconnu: {golden_path.name}")
    return data


def _percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    if not ordered:
        return 0.0
    if len(ordered) == 1:
        return ordered[0]
    pos = (len(ordered) - 1) * (pct / 100.0)
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    frac = pos - low
    return ordered[low] * (1 - frac) + ordered[high] * frac


def _metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    valid = [row for row in rows if not row.get("invalid")]
    positives = [row for row in valid if not row["expected_none"]]
    negatives = [row for row in valid if row["expected_none"]]
    latencies = [float(row.get("latency_ms") or 0.0) for row in valid]
    recall_at: dict[str, float | None] = {}
    for k in (1, 3, 5):
        if positives:
            hits = sum(
                1 for row in positives
                if row.get("hit_ranks") and row["hit_ranks"].get(str(k), False)
            )
            recall_at[str(k)] = round(hits / len(positives), 4)
        else:
            recall_at[str(k)] = None
    return {
        "count": len(valid),
        "invalid_count": len(rows) - len(valid),
        "positive_count": len(positives),
        "negative_count": len(negatives),
        "recall_at": recall_at,
        "quality_false_negative": sum(
            1 for row in positives if not row["quality"]
        ),
        "quality_false_positive": sum(
            1 for row in negatives if row["quality"]
        ),
        "quality_on_miss": sum(
            1 for row in positives if row["quality"] and row["hit_rank"] is None
        ),
        "latency_ms_p50": round(_percentile(latencies, 50), 1),
        "latency_ms_p95": round(_percentile(latencies, 95), 1),
    }


def evaluate_golden(
    cases: list[dict[str, Any]],
    search_fn: Callable[[str, int], dict[str, Any]],
    *,
    limit: int = 5,
    identity: dict[str, Any] | None = None,
    phrase_hit_fn: Callable[[str], int] | None = None,
    exclude_holdout: bool = False,
    warm_up: bool = False,
) -> dict[str, Any]:
    if exclude_holdout:
        cases = [case for case in cases if not case.get("holdout")]
    if warm_up and cases:
        # Hors chronometre : le premier appel peut payer ensure_index()/build_index().
        search_fn(WARMUP_QUERY, 1)
    rows: list[dict[str, Any]] = []
    latencies: list[float] = []
    for case in cases:
        phrase_hits: int | None = None
        invalid = False
        if case.get("expected_none") and phrase_hit_fn is not None:
            phrase_hits = int(phrase_hit_fn(case["query"]) or 0)
            invalid = phrase_hits > 0
        started = time.perf_counter()
        res = search_fn(case["query"], limit) or {}
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        latencies.append(elapsed_ms)
        hits = res.get("hits") if isinstance(res.get("hits"), list) else []
        paths = [str(hit.get("path") or "") for hit in hits[:limit] if isinstance(hit, dict)]
        expected = list(case.get("expected_paths") or []) + list(
            case.get("acceptable_paths") or []
        )
        hit_rank: int | None = None
        if not case.get("expected_none"):
            for idx, path in enumerate(paths, start=1):
                if path in expected:
                    hit_rank = idx
                    break
        hit_ranks = {
            str(k): bool(hit_rank is not None and hit_rank <= k) for k in (1, 3, 5)
        }
        rows.append({
            "id": case["id"],
            "query": case["query"],
            "category": case.get("category", ""),
            "holdout": bool(case.get("holdout")),
            "volatile": bool(case.get("volatile")),
            "expected_none": bool(case.get("expected_none")),
            "covered": bool(res.get("covered")),
            "quality": bool(res.get("quality")),
            "hit_rank": hit_rank,
            "hit_ranks": hit_ranks,
            "paths": paths,
            "latency_ms": round(elapsed_ms, 1),
            "invalid": invalid,
            "phrase_hits": phrase_hits,
        })
    if exclude_holdout:
        calibration = [row for row in rows if not row["holdout"] and not row["volatile"]]
        holdout = []
        volatile = [row for row in rows if row["volatile"]]
    else:
        calibration = [row for row in rows if not row["holdout"] and not row["volatile"]]
        holdout = [row for row in rows if row["holdout"] and not row["volatile"]]
        volatile = [row for row in rows if row["volatile"]]
    identity = identity or {}
    return {
        "indexRunId": identity.get("indexRunId"),
        "indexHash": identity.get("indexHash", ""),
        "scoringVersion": identity.get("scoringVersion", ""),
        "summary": {
            **_metrics(rows),
            "latency_ms_mean": round(statistics.mean(latencies), 1) if latencies else 0.0,
        },
        "groups": {
            "calibration": _metrics(calibration),
            "holdout": _metrics(holdout),
            "volatile": _metrics(volatile),
        },
        "invalid": [
            {
                "id": row["id"],
                "query": row["query"],
                "phrase_hits": row["phrase_hits"],
            }
            for row in rows
            if row["invalid"]
        ],
        "cases": rows,
    }


def default_phrase_hits(query: str) -> int:
    """Nombre de chunks contenant la requete comme phrase exacte FTS5."""
    import sqlite3

    from sources import corpus

    phrase = corpus._normalize(query).replace('"', " ").strip()
    if not phrase:
        return 0
    conn = sqlite3.connect(f"file:{corpus.INDEX_PATH}?mode=ro", uri=True)
    try:
        return int(
            conn.execute(
                "SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH ?",
                ('"%s"' % phrase,),
            ).fetchone()[0]
        )
    finally:
        conn.close()


def default_search(query: str, limit: int) -> dict[str, Any]:
    from routes import rag
    from sources import corpus

    res = corpus.search_multi(query, limit)
    res = rag._with_quality(res)
    return rag._with_freshness(res)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evalue le golden set RAG")
    parser.add_argument("--golden", type=Path, default=DEFAULT_GOLDEN)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--exclude-holdout", action="store_true",
        help="N'execute pas les cas holdout (pour les runs intermediaires des lots)",
    )
    args = parser.parse_args(argv)
    try:
        cases = load_cases(args.golden)
    except (OSError, ValueError) as exc:
        print(f"Erreur: {exc}", file=sys.stderr)
        return 2
    from routes import rag
    from sources import corpus

    identity = rag._with_freshness({"corpusVersion": corpus._read_version()})
    report = evaluate_golden(
        cases,
        default_search,
        limit=args.limit,
        identity=identity,
        phrase_hit_fn=default_phrase_hits,
        exclude_holdout=args.exclude_holdout,
        warm_up=True,
    )
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(
            f"indexRunId={report['indexRunId']} indexHash={report['indexHash'][:12]} "
            f"scoringVersion={report['scoringVersion']}"
        )
        for name in ("calibration", "holdout", "volatile"):
            data = report["groups"][name]
            print(
                f"{name}: n={data['count']} invalid={data['invalid_count']} "
                f"recall@1={data['recall_at']['1']} recall@3={data['recall_at']['3']} "
                f"recall@5={data['recall_at']['5']} "
                f"FN_quality={data['quality_false_negative']} "
                f"FP_quality={data['quality_false_positive']} "
                f"quality_on_miss={data['quality_on_miss']} "
                f"p50={data['latency_ms_p50']}ms p95={data['latency_ms_p95']}ms"
            )
        print(f"invalid: {report['invalid']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
