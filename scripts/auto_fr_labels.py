#!/usr/bin/env python3
"""Etiquetage FR automatique apres collecte, fail-open et plafonne.

Selectionne les fiches EN de l'index qui n'ont pas d'etiquette valide pour
leur `source_sha256` courant, en etiquete au plus 500 par nuit via
`scripts/run_fr_labels.py` (prompt fr-labels-v2, validateur courant,
concurrence 4), s'arrete si le compteur hebdomadaire OpenCode depasse 60 %,
puis met a jour l'index de facon incrementale.

Le dossier persistant ne contient que des `.jsonl` (`labels.jsonl`), jamais
de Markdown. Toute erreur est avalee et journalisee : la collecte ne doit
jamais etre bloquee.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.logging_setup import configure_logging, log_event  # noqa: E402
from sources import corpus  # noqa: E402
from sources import fr_labeling as fl  # noqa: E402

logger = logging.getLogger("websearch-agent.corpus")

OPENCODE_USAGE_URL = "https://opencode.ai/inference/go/v1/usage"
OPENCODE_SESSION = "websearch-agent:fr-labels-auto"
DEFAULT_MAX_PER_NIGHT = 500
DEFAULT_WEEKLY_LIMIT_PERCENT = 60.0
DEFAULT_CONCURRENCY = 4
DEFAULT_BATCH_SIZE = 50


def _as_utc(now: datetime | None) -> datetime:
    value = now or datetime.now(timezone.utc)
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def night_key(now: datetime | None = None) -> str:
    """Cle de nuit : une nuit 22h-08h Paris partage la date de son debut."""
    value = _as_utc(now)
    try:
        local = value.astimezone(ZoneInfo("Europe/Paris"))
    except Exception:  # pragma: no cover - tzdata absente
        logger.debug("Europe/Paris indisponible, date UTC utilisee", exc_info=True)
        local = value
    if local.hour < 12:
        local -= timedelta(days=1)
    return local.strftime("%Y-%m-%d")


def _extract_weekly_percent(data: Any) -> float | None:
    if not isinstance(data, dict):
        return None
    usage = data.get("usage")
    if not isinstance(usage, dict):
        return None
    weekly = usage.get("weekly")
    if isinstance(weekly, dict):
        value = weekly.get("percent")
    else:
        value = weekly
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def fetch_weekly_usage_percent(
    api_key: str | None = None,
    *,
    transport: Callable[[str, dict[str, str], float], tuple[int, Any]] | None = None,
) -> float | None:
    """Compteur hebdomadaire OpenCode en pourcentage, None si indisponible."""
    try:
        if api_key is None:
            from core.secrets import get_secret

            api_key = get_secret("OPENCODE_API_KEY")
        if not api_key:
            return None
        if transport is None:
            import requests

            def transport(url: str, headers: dict[str, str], timeout: float):
                response = requests.get(url, headers=headers, timeout=timeout)
                return response.status_code, response.json()

        status, data = transport(
            OPENCODE_USAGE_URL,
            {
                "Authorization": f"Bearer {api_key}",
                "x-opencode-session": OPENCODE_SESSION,
            },
            20.0,
        )
        if status != 200:
            return None
        return _extract_weekly_percent(data)
    except Exception as exc:
        logger.debug("compteur OpenCode illisible: %s", exc)
        return None


def _label_sha_map(label_shas: dict[str, Any] | None) -> dict[str, str]:
    result: dict[str, str] = {}
    for path, value in (label_shas or {}).items():
        if isinstance(value, (tuple, list)) and value:
            value = value[0]
        sha = str(value or "").strip().lower()
        if path and sha:
            result[str(path)] = sha
    return result


def load_label_shas() -> dict[str, str]:
    """SHA des etiquettes valides connues (versionnees + dossier persistant)."""
    return _label_sha_map(corpus._load_fr_labels())


def select_unlabeled_en(
    index_path: Path,
    label_shas: dict[str, Any] | None,
    *,
    limit: int = DEFAULT_MAX_PER_NIGHT,
    collection: str | None = None,
) -> list[dict[str, Any]]:
    """Fiches EN sans etiquette valide pour leur SHA, plus recentes d'abord."""
    if limit <= 0:
        return []
    labels = _label_sha_map(label_shas)
    conn = sqlite3.connect(f"file:{Path(index_path)}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        query = (
            "SELECT path, corpus, title, body, sha256, "
            "COALESCE(updated_at, 0) AS updated_at FROM chunks"
        )
        params: list[Any] = []
        if collection:
            query += " WHERE corpus = ?"
            params.append(collection)
        rows = conn.execute(query, params).fetchall()
    finally:
        conn.close()
    selected: list[dict[str, Any]] = []
    for row in rows:
        path = str(row["path"] or "")
        sha = str(row["sha256"] or "").strip().lower()
        body = str(row["body"] or "")
        if not path or not sha or labels.get(path) == sha:
            continue
        if not fl.is_english_text(body):
            continue
        selected.append({
            "path": path,
            "corpus": str(row["corpus"] or ""),
            "title": str(row["title"] or ""),
            "body": body,
            "sha256": sha,
            "updated_at": float(row["updated_at"] or 0.0),
        })
    selected.sort(key=lambda row: (-row["updated_at"], row["path"]))
    return selected[: int(limit)]


def append_labels_jsonl(persist_path: Path, labels: list[dict[str, Any]]) -> int:
    """Ajoute les etiquettes valides au JSONL persistant (jamais de .md)."""
    path = Path(persist_path)
    if path.suffix != ".jsonl":
        raise ValueError(f"seul un fichier .jsonl est autorise: {path.name}")
    if not labels:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("a", encoding="utf-8") as handle:
        for record in labels:
            if not isinstance(record, dict) or not record.get("path"):
                continue
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1
        handle.flush()
        try:
            os.fsync(handle.fileno())
        except OSError as exc:
            logger.debug("fsync etiquettes FR impossible: %s", exc)
    try:
        os.chmod(path, 0o600)
    except OSError as exc:
        logger.debug("chmod etiquettes FR impossible: %s", exc)
    return count


def _label_text(record: dict[str, Any]) -> str:
    title = str(record.get("title_fr") or "").strip()
    raw_keywords = record.get("keywords_fr")
    if isinstance(raw_keywords, list):
        keywords = " ".join(
            str(item).strip() for item in raw_keywords if str(item).strip()
        )
    else:
        keywords = str(raw_keywords or "").strip()
    summary = str(record.get("summary_fr") or "").strip()
    return " ".join(part for part in (title, keywords, summary) if part).strip()


def update_index_labels(
    index_path: Path, labels: list[dict[str, Any]]
) -> dict[str, Any]:
    """Met a jour uniquement les lignes etiquetees (FTS via triggers)."""
    records = [record for record in labels if isinstance(record, dict)]
    if not records:
        return {"ok": True, "updated": 0}
    path = Path(index_path)
    if not path.is_file():
        raise FileNotFoundError(f"index introuvable: {path}")
    conn = sqlite3.connect(str(path), timeout=10)
    try:
        conn.execute("PRAGMA busy_timeout=10000")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(chunks)")}
        if "labels_fr" not in columns:
            raise RuntimeError("index sans colonne labels_fr (migration v4 requise)")
        updated = 0
        now_paths: set[str] = set()
        for record in records:
            rel = str(record.get("path") or "").strip()
            sha = str(record.get("source_sha256") or "").strip().lower()
            text = _label_text(record)
            if not rel or not sha or not text:
                continue
            cursor = conn.execute(
                "UPDATE chunks SET labels_fr=? "
                "WHERE path=? AND sha256=? AND labels_fr!=?",
                (text, rel, sha, text),
            )
            if cursor.rowcount:
                updated += cursor.rowcount
                now_paths.add(rel)
        conn.commit()
        return {"ok": True, "updated": updated, "paths": sorted(now_paths)}
    finally:
        conn.close()


def _write_batch_db(path: Path, rows: list[dict[str, Any]]) -> None:
    conn = sqlite3.connect(str(path))
    try:
        conn.execute(
            "CREATE TABLE chunks (path TEXT, corpus TEXT, title TEXT, "
            "body TEXT, sha256 TEXT)"
        )
        conn.executemany(
            "INSERT INTO chunks VALUES (?, ?, ?, ?, ?)",
            [
                (
                    row["path"],
                    str(row.get("corpus") or ""),
                    str(row.get("title") or ""),
                    str(row.get("body") or ""),
                    str(row.get("sha256") or ""),
                )
                for row in rows
            ],
        )
        conn.commit()
    finally:
        conn.close()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not path.is_file():
        return records
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def default_runner(
    rows: list[dict[str, Any]], work_dir: Path, concurrency: int
) -> dict[str, Any]:
    """Lance `scripts/run_fr_labels.py` sur une copie de travail .backup."""
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    db_path = work_dir / "batch.backup.sqlite"
    _write_batch_db(db_path, rows)
    out_dir = work_dir / "out"
    report_path = work_dir / "report.json"
    review_path = work_dir / "review.md"
    cmd = [
        sys.executable,
        str(ROOT / "scripts" / "run_fr_labels.py"),
        "--db", str(db_path),
        "--sample", str(len(rows)),
        "--concurrency", str(max(1, int(concurrency))),
        "--out", str(out_dir),
        "--report", str(report_path),
        "--review", str(review_path),
        "--no-exclude-holdout",
    ]
    timeout = max(600, len(rows) * 120)
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(ROOT),
            env=os.environ.copy(),
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"lancement run_fr_labels impossible: {exc}") from exc
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()[-500:]
        raise RuntimeError(
            f"run_fr_labels a echoue (code {proc.returncode}): {detail}"
        )
    report: dict[str, Any] = {}
    if report_path.is_file():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise RuntimeError(f"rapport run_fr_labels illisible: {exc}") from exc
    order = {str(row["path"]): index for index, row in enumerate(rows)}
    labels = _read_jsonl(out_dir / "checkpoint.jsonl")
    labels.sort(key=lambda record: order.get(str(record.get("path") or ""), 10**9))
    rejected = len(_read_jsonl(out_dir / "rejects.jsonl"))
    return {
        "labels": labels,
        "attempted": int(report.get("attempted") or len(rows)),
        "rejected": rejected,
        "errors_by_type": report.get("errors_by_type") or {},
        "ok": True,
    }


def _default_state_path(persist_path: Path) -> Path:
    parent = Path(persist_path).resolve().parent
    return parent.parent / f"{parent.name}-state.json"


def _load_state(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        logger.debug("etat etiquettes FR illisible (%s): %s", path, exc)
        return {}
    return data if isinstance(data, dict) else {}


def _save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError as exc:
            logger.debug("nettoyage etat etiquettes FR impossible: %s", exc)
        raise


def run_auto_fr_labels(
    *,
    index_path: Path | None = None,
    persist_path: Path | None = None,
    state_path: Path | None = None,
    max_per_night: int = DEFAULT_MAX_PER_NIGHT,
    weekly_limit_percent: float = DEFAULT_WEEKLY_LIMIT_PERCENT,
    usage_getter: Callable[[], float | None] | None = None,
    runner: Callable[[list[dict[str, Any]], Path, int], dict[str, Any]] | None = None,
    indexer: Callable[[], Any] | None = None,
    batch_size: int = DEFAULT_BATCH_SIZE,
    now: datetime | None = None,
    concurrency: int = DEFAULT_CONCURRENCY,
    label_shas: dict[str, Any] | None = None,
    collection: str | None = None,
) -> dict[str, Any]:
    """Execute un passage nocturne d'etiquetage, sans jamais lever."""
    current = _as_utc(now)
    night = night_key(current)
    index_path = Path(index_path or corpus.INDEX_PATH)
    persist_path = Path(
        persist_path or (corpus.FR_LABELS_PERSIST_ROOT / "labels.jsonl")
    )
    state_path = Path(state_path) if state_path else _default_state_path(persist_path)
    getter = usage_getter or fetch_weekly_usage_percent
    run_batch = runner or default_runner
    summary: dict[str, Any] = {
        "ok": True,
        "night": night,
        "collection": collection,
        "selected": 0,
        "attempted": 0,
        "labeled": 0,
        "rejected": 0,
        "opencode_weekly_percent": None,
        "skipped_reason": None,
        "error": "",
    }

    def finish() -> dict[str, Any]:
        log_event(
            logger,
            "corpus.fr_labels.auto",
            level=logging.INFO if summary["ok"] else logging.WARNING,
            msg="etiquetage FR automatique",
            night=night,
            collection=summary["collection"],
            labeled=summary["labeled"],
            rejected=summary["rejected"],
            attempted=summary["attempted"],
            selected=summary["selected"],
            opencode_weekly_percent=summary["opencode_weekly_percent"],
            skipped_reason=summary["skipped_reason"],
            error=summary["error"],
        )
        return summary

    try:
        weekly = getter()
        if weekly is None:
            summary["skipped_reason"] = "opencode_usage_indisponible"
            return finish()
        weekly = float(weekly)
        summary["opencode_weekly_percent"] = weekly
        if weekly > float(weekly_limit_percent):
            summary["skipped_reason"] = "opencode_weekly_limite"
            return finish()

        state = _load_state(state_path)
        used = int(state.get("count") or 0) if state.get("night") == night else 0
        if used >= int(max_per_night):
            summary["skipped_reason"] = "quota_nuit"
            return finish()
        remaining = int(max_per_night) - used

        label_map = (
            _label_sha_map(label_shas)
            if label_shas is not None
            else load_label_shas()
        )
        selected = select_unlabeled_en(
            index_path, label_map, limit=remaining, collection=collection
        )
        summary["selected"] = len(selected)
        if not selected:
            summary["skipped_reason"] = "aucune_fiche"
            return finish()

        accepted: list[dict[str, Any]] = []
        temp_root = Path(tempfile.mkdtemp(prefix="fr-labels-auto-"))
        try:
            step = max(1, int(batch_size))
            for offset in range(0, len(selected), step):
                batch = selected[offset:offset + step]
                work_dir = temp_root / f"batch-{offset // step}"
                work_dir.mkdir(parents=True, exist_ok=True)
                try:
                    result = run_batch(batch, work_dir, int(concurrency)) or {}
                except Exception as exc:
                    summary["ok"] = False
                    summary["error"] = f"{type(exc).__name__}: {exc}"
                    break
                labels = [
                    record for record in (result.get("labels") or [])
                    if isinstance(record, dict)
                ]
                written = append_labels_jsonl(persist_path, labels)
                accepted.extend(labels)
                summary["labeled"] += written
                summary["rejected"] += int(result.get("rejected") or 0)
                summary["attempted"] += int(result.get("attempted") or len(batch))
                state = {"night": night, "count": used + len(batch)}
                _save_state(state_path, state)
                used = int(state["count"])
                if not summary["ok"]:
                    break
                try:
                    next_weekly = getter()
                except Exception as exc:
                    logger.debug("compteur OpenCode illisible apres lot: %s", exc)
                    next_weekly = None
                if next_weekly is None:
                    summary["skipped_reason"] = "opencode_usage_indisponible"
                    break
                next_weekly = float(next_weekly)
                summary["opencode_weekly_percent"] = next_weekly
                if next_weekly > float(weekly_limit_percent):
                    summary["skipped_reason"] = "opencode_weekly_limite"
                    break
        finally:
            shutil.rmtree(temp_root, ignore_errors=True)

        if accepted:
            run_index = indexer
            if run_index is None:
                def run_index() -> dict[str, Any]:
                    return update_index_labels(index_path, accepted)
            try:
                indexed = run_index()
                summary["indexed"] = indexed
            except Exception as exc:
                summary["ok"] = False
                summary["error"] = f"index: {type(exc).__name__}: {exc}"
        return finish()
    except Exception as exc:
        summary["ok"] = False
        summary["error"] = f"{type(exc).__name__}: {exc}"
        return finish()


def after_import(**kwargs: Any) -> dict[str, Any]:
    """Accroche post-import fail-open : ne bloque jamais la collecte."""
    try:
        return run_auto_fr_labels(**kwargs)
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        try:
            log_event(
                logger,
                "corpus.fr_labels.auto",
                level=logging.WARNING,
                msg="etiquetage FR automatique",
                labeled=0,
                rejected=0,
                opencode_weekly_percent=None,
                skipped_reason="erreur",
                error=error,
            )
        except Exception:
            logger.warning("journalisation etiquettes FR impossible: %s", exc)
        return {"ok": False, "error": error}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Etiquetage FR automatique des nouvelles fiches EN."
    )
    parser.add_argument("--index", type=Path, default=None,
                        help="index SQLite a lire/mettre a jour (defaut: data/corpus.sqlite)")
    parser.add_argument("--labels-out", type=Path, default=None,
                        help="fichier JSONL persistant (defaut: data/fr-labels/labels.jsonl)")
    parser.add_argument("--max-per-night", type=int, default=DEFAULT_MAX_PER_NIGHT)
    parser.add_argument("--collection", default=None,
                        help="limiter a une collection importee (ex. collect-YYMMDD-urls)")
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY)
    parser.add_argument("--weekly-limit", type=float,
                        default=DEFAULT_WEEKLY_LIMIT_PERCENT)
    parser.add_argument("--dry-run", action="store_true",
                        help="selectionne seulement, aucun appel IA")
    parser.add_argument("--no-index", action="store_true",
                        help="ne pas mettre a jour l'index apres etiquetage")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging()
    if args.dry_run:
        labels = load_label_shas()
        rows = select_unlabeled_en(
            Path(args.index or corpus.INDEX_PATH),
            labels,
            limit=args.max_per_night,
            collection=args.collection,
        )
        print(json.dumps({
            "dry_run": True,
            "collection": args.collection,
            "selected": len(rows),
            "paths": [row["path"] for row in rows],
            "opencode_weekly_percent": fetch_weekly_usage_percent(),
        }, ensure_ascii=False, indent=2))
        return 0
    summary = run_auto_fr_labels(
        index_path=args.index,
        persist_path=args.labels_out,
        max_per_night=args.max_per_night,
        weekly_limit_percent=args.weekly_limit,
        batch_size=args.batch_size,
        concurrency=args.concurrency,
        collection=args.collection,
        indexer=(lambda: {"ok": True, "updated": 0}) if args.no_index else None,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
