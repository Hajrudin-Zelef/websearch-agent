#!/usr/bin/env python3
"""Collecte les nouveautes des flux RSS IA/tech et met a jour le corpus.

Usage :
  ./venv/bin/python scripts/collect_feeds.py --dry-run --ignore-window --limit 3
  ./venv/bin/python scripts/collect_feeds.py
  ./venv/bin/python scripts/collect_feeds.py --feeds openai,techcrunch

Par defaut : selection IA/tech de `sources/news_rss.py`, fenetre 7 jours,
10 entrees max par flux, 40 entrees max par run ; execution uniquement de
22:00 a 08:00 (Europe/Paris) sauf --ignore-window.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sources import collector, feed_collector, news_rss


def _load_env() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        print("python-dotenv absent : variables d'environnement non chargees", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Collecte les nouveautes des flux RSS et met a jour le corpus RAG."
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="recupere et valide dans le staging sans importer ni modifier l'etat")
    parser.add_argument("--ignore-window", action="store_true",
                        help="traite meme hors de la fenetre nocturne (22h-08h Europe/Paris)")
    parser.add_argument("--days", type=int, default=7,
                        help="fenetre de fraicheur en jours (defaut: 7)")
    parser.add_argument("--max-per-feed", type=int, default=10,
                        help="entrees max par flux (defaut: 10)")
    parser.add_argument("--limit", type=int, default=40,
                        help="entrees max par run (defaut: 40)")
    parser.add_argument("--feeds", default=None,
                        help="cles de flux separees par des virgules (defaut: selection IA/tech)")
    parser.add_argument("--all-feeds", action="store_true",
                        help="utiliser les 112 flux de news_rss.FEEDS")
    parser.add_argument("--collection", default=None,
                        help="nom de collection (defaut: collect-YYMMDD-veille-ia)")
    parser.add_argument("--push", action="store_true",
                        help="pousse le depot corpus apres l'import (desactive par defaut)")
    parser.add_argument("--corpus-dir", default=None, help="dossier du corpus de base")
    parser.add_argument("--corpus-repo", default=None, help="depot git du corpus")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    paths = collector.default_paths()
    corpus_dir = Path(args.corpus_dir) if args.corpus_dir else paths["corpus"]
    corpus_repo = Path(args.corpus_repo) if args.corpus_repo else paths["repo"]
    if args.all_feeds:
        names = list(news_rss.FEEDS.keys())
    elif args.feeds:
        names = [name.strip() for name in args.feeds.split(",") if name.strip()]
    else:
        names = None
    try:
        summary = feed_collector.collect_feeds(
            feed_state_path=paths["feed_state"],
            corpus_dir=corpus_dir,
            errors_path=paths["feed_errors"],
            lock_path=paths["lock"],
            write_lock_path=paths.get("write_lock"),
            corpus_repo=corpus_repo,
            collection=args.collection,
            feed_names=names,
            days=args.days,
            max_per_feed=args.max_per_feed,
            limit=args.limit,
            dry_run=args.dry_run,
            ignore_window=args.ignore_window,
            dedup_db_path=paths.get("dedup_db"),
            corpus_index_path=paths.get("corpus_index"),
            push=args.push,
        )
    except collector.CollectError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("ok") else 2


if __name__ == "__main__":
    _load_env()
    raise SystemExit(main())
