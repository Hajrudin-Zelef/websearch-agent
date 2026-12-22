#!/usr/bin/env python3
"""Collecte les URLs deposees dans l'inbox et met a jour le corpus.

Usage :
  ./venv/bin/python scripts/collect_urls.py --dry-run --ignore-window --limit 1
  ./venv/bin/python scripts/collect_urls.py
  ./venv/bin/python scripts/collect_urls.py --force --push

L'inbox par defaut est `data/url_inbox.txt` (une URL par ligne, Markdown accepte).
La collecte ne s'execute que de 22:00 a 08:00 (Europe/Paris) sauf --ignore-window.
Les URLs traitees ou bloquees (CAPTCHA) sont retirees du fichier ; les erreurs
temporaires sont retentees avec backoff et journalisees dans `data/url_errors.jsonl`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sources import collector


def _load_env() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        print("python-dotenv absent : variables d'environnement non chargees", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Collecte les URLs de l'inbox et met a jour le corpus RAG."
    )
    parser.add_argument("--dry-run", action="store_true",
                        help="recupere et valide dans le staging sans importer ni modifier l'etat")
    parser.add_argument("--force", action="store_true",
                        help="ignore le delai de retry des URLs en erreur")
    parser.add_argument("--ignore-window", action="store_true",
                        help="traite meme hors de la fenetre nocturne (22h-08h Europe/Paris)")
    parser.add_argument("--limit", type=int, default=None,
                        help="nombre maximal d'URLs traitees par run")
    parser.add_argument("--collection", default=None,
                        help="nom de collection (defaut: collect-YYMMDD-urls)")
    parser.add_argument("--push", action="store_true",
                        help="pousse le depot corpus apres l'import (desactive par defaut)")
    parser.add_argument("--inbox", default=None, help="chemin du fichier d'inbox")
    parser.add_argument("--corpus-dir", default=None, help="dossier du corpus de base")
    parser.add_argument("--corpus-repo", default=None, help="depot git du corpus")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    paths = collector.default_paths()
    inbox = Path(args.inbox) if args.inbox else paths["inbox"]
    corpus_dir = Path(args.corpus_dir) if args.corpus_dir else paths["corpus"]
    corpus_repo = Path(args.corpus_repo) if args.corpus_repo else paths["repo"]
    try:
        summary = collector.collect_urls(
            inbox_path=inbox,
            corpus_dir=corpus_dir,
            state_path=paths["state"],
            errors_path=paths["errors"],
            lock_path=paths["lock"],
            write_lock_path=paths.get("write_lock"),
            corpus_repo=corpus_repo,
            collection=args.collection,
            dry_run=args.dry_run,
            ignore_backoff=args.force,
            ignore_window=args.ignore_window,
            dedup_db_path=paths.get("dedup_db"),
            corpus_index_path=paths.get("corpus_index"),
            limit=args.limit,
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
