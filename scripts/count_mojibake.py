"""Compte le mojibake UTF-8 (decode en cp1252/latin-1) par collection.

Usage :
  python scripts/count_mojibake.py [--db data/corpus.sqlite.backup]
      [--out eval/rag-fr-labels/mojibake-report.json]

Lit uniquement une copie `.backup` de l'index, en lecture seule. Ne corrige
rien : le rapport sert a dimensionner la correction a l'indexation (etape 2).
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "data" / "corpus.sqlite.backup"
DEFAULT_OUT = ROOT / "eval" / "rag-fr-labels" / "mojibake-report.json"

# Sequences typiques d'un texte UTF-8 relu en cp1252/latin-1. Les formes
# longues d'abord : le comptage en une passe evite de compter aussi le
# prefixe generique (â€) a l'interieur d'une forme precise (â€™).
MOJIBAKE_SEQUENCES: tuple[str, ...] = (
    "â€™", "â€˜", "â€œ", "â€�", "â€“", "â€”", "â€¦", "â€¢", "â‚¬",
    "â„¢", "â€", "â¢",
    "Ã©", "Ã¨", "Ãª", "Ã«", "Ã ", "Ã¢", "Ã§", "Ã´", "Ã®", "Ã¯",
    "Ã¹", "Ã»", "Ã¼", "Ã¶", "Ã¤", "ÃŸ", "Ã±", "Ã³", "Ã­", "Ã¡",
    "Ã‰", "Ãˆ", "Ã‡", "Ã€", "Ã”", "ÃŽ",
    "Â¶", "Â·", "Â©", "Â®", "Â°", "Â±", "Âµ", "Â«", "Â»", "Â ",
    "ðŸ", "ï¿½",
)
_PATTERN = re.compile(
    "|".join(re.escape(seq) for seq in sorted(MOJIBAKE_SEQUENCES, key=len, reverse=True))
)
_EXAMPLE_CONTEXT = 40


def _excerpt(text: str, start: int, end: int) -> str:
    lo = max(0, start - _EXAMPLE_CONTEXT)
    hi = min(len(text), end + _EXAMPLE_CONTEXT)
    return " ".join(text[lo:hi].split())


def count_mojibake(db_path: Path) -> dict[str, Any]:
    """Rapport mojibake d'une copie .backup (lecture seule, refus sinon)."""
    if ".backup" not in db_path.name:
        raise ValueError(
            f"refus: {db_path.name} n'est pas une copie .backup "
            "(jamais la base de production)"
        )
    if not db_path.is_file():
        raise ValueError(f"base introuvable: {db_path}")
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            rows = conn.execute(
                "SELECT path, corpus, title, keywords, body FROM chunks"
            ).fetchall()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise ValueError(f"lecture impossible: {exc}") from exc

    by_collection: dict[str, dict[str, Any]] = {}
    global_sequences: Counter[str] = Counter()
    total = affected = occurrences = 0
    for path, corpus, title, keywords, body in rows:
        collection = str(corpus or "")
        entry = by_collection.setdefault(collection, {
            "total_fiches": 0,
            "affected_fiches": 0,
            "occurrences": 0,
            "examples": [],
        })
        entry["total_fiches"] += 1
        total += 1
        text = "\n".join(str(part or "") for part in (title, keywords, body))
        matches = list(_PATTERN.finditer(text))
        if not matches:
            continue
        affected += 1
        occurrences += len(matches)
        entry["affected_fiches"] += 1
        entry["occurrences"] += len(matches)
        global_sequences.update(match.group(0) for match in matches)
        for match in matches:
            if len(entry["examples"]) >= 10:
                break
            entry["examples"].append({
                "path": str(path or ""),
                "sequence": match.group(0),
                "excerpt": _excerpt(text, match.start(), match.end()),
            })

    for entry in by_collection.values():
        entry["affected_pct"] = (
            round(100.0 * entry["affected_fiches"] / entry["total_fiches"], 2)
            if entry["total_fiches"] else 0.0
        )
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "db_file": db_path.name,
        "sequences_searched": list(MOJIBAKE_SEQUENCES),
        "total_fiches": total,
        "affected_fiches": affected,
        "affected_pct": round(100.0 * affected / total, 2) if total else 0.0,
        "occurrences": occurrences,
        "top_sequences": [
            {"sequence": seq, "occurrences": count}
            for seq, count in global_sequences.most_common(20)
        ],
        "by_collection": dict(sorted(by_collection.items())),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compte le mojibake par collection")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    try:
        report = count_mojibake(args.db)
    except ValueError as exc:
        print(f"Erreur: {exc}", file=sys.stderr)
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.out.with_suffix(args.out.suffix + ".tmp")
    tmp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    tmp.replace(args.out)
    print(
        f"{report['affected_fiches']}/{report['total_fiches']} fiches touchees "
        f"({report['affected_pct']}%), {report['occurrences']} occurrences "
        f"-> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
