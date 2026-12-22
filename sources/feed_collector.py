"""Collecte automatique de veille depuis une selection de flux RSS IA/tech.

Reutilise `sources.news_rss.FEEDS` (selection configuree), `feedparser`,
`CollectionStaging`, l'etat `data/feed_seen.json` et le meme import que les URLs.
Repli Jina uniquement quand le flux ne fournit pas assez de texte.
"""

from __future__ import annotations

import calendar
import json
import logging
import shutil
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import feedparser

from sources import collect_clean, collect_fetch, collect_window, news_rss, write_lock
from sources import collect_format as fmt
from sources import collector
from sources.collector import CollectionStaging, FileLock, run_import_collect

logger = logging.getLogger("websearch-agent.collector.feeds")

ROOT = Path(__file__).resolve().parent.parent
MIN_FEED_CONTENT = 150

AI_TECH_FEEDS: tuple[str, ...] = (
    "techcrunch",
    "theverge",
    "wired",
    "arstechnica",
    "mit_tech_review",
    "hackernews",
    "openai",
    "deepmind",
    "google_ai",
    "huggingface",
    "stability_ai",
    "simonwillison",
    "arxiv_cs_ai",
    "arxiv_cs_lg",
    "arxiv_cs_cl",
    "arxiv_cs_cv",
    "github_blog",
    "cloudflare",
    "google_research",
    "mozilla",
)


def select_feeds(names: list[str] | None = None) -> list[tuple[str, str]]:
    """Retourne les (cle, url) des flux demandes, en ignorant les cles inconnues."""
    wanted = list(AI_TECH_FEEDS if names is None else names)
    selected: list[tuple[str, str]] = []
    for key in wanted:
        url = news_rss.FEEDS.get(key)
        if url:
            selected.append((key, url))
        else:
            logger.warning("flux RSS inconnu ignore: %s", key)
    return selected


def entry_published(entry: dict) -> float | None:
    """Timestamp de publication d'une entree (published_parsed/updated_parsed)."""
    for key in ("published_parsed", "updated_parsed"):
        value = entry.get(key)
        if value is None:
            continue
        if isinstance(value, (int, float)):
            return float(value)
        try:
            return float(calendar.timegm(tuple(value)[:9]))
        except (TypeError, ValueError, OverflowError):
            logger.debug("date de publication illisible (%s)", key)
    return None


def entry_content(entry: dict) -> str:
    """Texte de l'entree : content le plus long, sinon summary/description."""
    raw = ""
    blocks = entry.get("content")
    if isinstance(blocks, list):
        candidates = [
            str(block.get("value") or "")
            for block in blocks
            if isinstance(block, dict) and block.get("value")
        ]
        if candidates:
            raw = max(candidates, key=len)
    if not raw:
        raw = str(entry.get("summary") or entry.get("description") or "")
    return fmt.html_to_text(raw)


def load_feed_entries(url: str) -> list[dict]:
    """Charge un flux via feedparser ; retourne ses entrees (jamais None)."""
    parsed = feedparser.parse(url)
    entries = list(parsed.get("entries", []) or []) if isinstance(parsed, dict) else list(getattr(parsed, "entries", []) or [])
    if not entries:
        bozo = parsed.get("bozo") if isinstance(parsed, dict) else getattr(parsed, "bozo", 0)
        if bozo:
            exc = parsed.get("bozo_exception") if isinstance(parsed, dict) else getattr(parsed, "bozo_exception", None)
            logger.warning("flux RSS illisible (%s): %s", urlsplit(url).hostname, exc)
    return entries


def _append_feed_error(
    path: Path,
    feed: str,
    url: str,
    error: str,
    now: datetime,
    *,
    kind: str = "error",
) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(
        {
            "ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "kind": kind,
            "feed": feed,
            "url": url,
            "error": error[:500],
        },
        ensure_ascii=False,
    )
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def _clean_title(value: str) -> str:
    return " ".join(fmt.html_to_text(value).split())


def collect_feeds(
    *,
    feed_state_path: Path,
    corpus_dir: Path,
    errors_path: Path,
    lock_path: Path,
    write_lock_path: Path | None = None,
    write_lock_timeout: float = 1800.0,
    corpus_repo: Path | None = None,
    staging_root: Path | None = None,
    collection: str | None = None,
    feed_names: list[str] | None = None,
    days: int = 7,
    max_per_feed: int = 10,
    limit: int | None = None,
    dry_run: bool = False,
    ignore_window: bool = False,
    dedup_db_path: Path | None = None,
    corpus_index_path: Path | None = None,
    feed_loader=None,
    fetcher=None,
    importer=None,
    container: str = "websearch-agent",
    push: bool = False,
    now: datetime | None = None,
) -> dict:
    """Collecte les nouveautes des flux retenus puis importe la collection."""
    now_dt = now or datetime.now(timezone.utc)
    now_ts = now_dt.timestamp()
    stamp = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    collection_name = collection or f"collect-{now_dt:%y%m%d}-veille-ia"
    feed_state_path = Path(feed_state_path)
    corpus_dir = Path(corpus_dir)
    errors_path = Path(errors_path)
    lock_path = Path(lock_path)

    summary: dict = {
        "ok": True,
        "dry_run": bool(dry_run),
        "imported": False,
        "collection": collection_name,
        "added": [],
        "skipped": [],
        "near_duplicates": [],
        "errors": [],
        "blocked": [],
        "staging_dir": "",
    }
    if not ignore_window:
        window = collect_window.window_status(now_dt)
        if not window["allowed"]:
            logger.info("collecte flux hors fenetre (%s)", window["local_time"])
            summary.update({"skipped": True, "reason": "hors_fenetre", "ok": True, "window": window})
            return summary

    write_guard = None
    if not dry_run:
        write_path = (
            Path(write_lock_path)
            if write_lock_path is not None
            else lock_path.parent / write_lock.DEFAULT_LOCK_NAME
        )
        write_guard = write_lock.CorpusWriteLock(write_path)
        try:
            acquired = write_guard.acquire(timeout=write_lock_timeout)
        except write_lock.WriteLockError as exc:
            message = f"verrou d'ecriture corpus indisponible ({write_path}): {exc}"
            logger.error(message)
            raise collector.CollectorError(message) from exc
        if not acquired:
            message = (
                f"verrou d'ecriture corpus occupe ({write_path}) "
                f"apres {write_lock_timeout:g}s"
            )
            logger.error(message)
            raise collector.CollectorError(message)

    lock = None if dry_run else FileLock(lock_path)
    if lock is not None:
        try:
            lock.__enter__()
        except collector.AlreadyRunning:
            if write_guard is not None:
                write_guard.release()
            logger.info("collecte deja en cours, run flux ignore")
            summary.update({"skipped": True, "reason": "already_running", "ok": True})
            return summary
    try:
        state = collector.load_state(feed_state_path, key="entries")
        entries_state: dict = state.setdefault("entries", {})
        global_index = None
        if dedup_db_path is not None:
            try:
                from sources import collect_dedup

                global_index = collect_dedup.GlobalDedupIndex(Path(dedup_db_path))
                summary["dedup_sync"] = global_index.sync_from_corpus(
                    Path(corpus_index_path) if corpus_index_path is not None else None,
                    corpus_dir=corpus_dir,
                )
            except Exception as exc:
                logger.warning("index anti-doublon global indisponible: %s", exc)
                global_index = None
        owns_stage = staging_root is None
        stage_dir = Path(staging_root) if staging_root is not None else Path(tempfile.mkdtemp(prefix="collect-feeds-"))
        summary["staging_dir"] = str(stage_dir)
        staging = CollectionStaging(
            stage_dir,
            collection_name,
            existing_collection_dir=corpus_dir / collection_name,
            now=now_dt,
            global_index=global_index,
        )
        limiter = collect_fetch.default_limiter() if fetcher is None else None
        fetch_fn = fetcher or (lambda url: collect_fetch.fetch_url(url, limiter=limiter))
        seen_this_run: set[str] = set()
        processed_slots = 0
        window = max(0, int(days)) * 86400
        done = False

        for feed_key, feed_url in select_feeds(feed_names):
            if done:
                break
            loader = feed_loader or load_feed_entries
            try:
                raw_entries = loader(feed_url) or []
            except Exception as exc:
                message = str(exc)[:500]
                summary["errors"].append({"feed": feed_key, "url": feed_url, "error": message})
                if not dry_run:
                    _append_feed_error(errors_path, feed_key, feed_url, message, now_dt)
                logger.warning("flux RSS %s en erreur: %s", feed_key, message)
                continue
            per_feed = 0
            for entry in raw_entries:
                if done:
                    break
                if per_feed >= max(1, int(max_per_feed)):
                    break
                if not isinstance(entry, dict):
                    continue
                link = str(entry.get("link") or "").strip()
                if not link:
                    continue
                try:
                    key = fmt.canonical_url(link)
                except ValueError as exc:
                    logger.debug("lien de flux ignore (%s): %s", feed_key, exc)
                    continue
                if key in entries_state or key in seen_this_run:
                    continue
                published = entry_published(entry)
                if published is not None and (now_ts - published) > window:
                    continue
                if limit is not None and limit > 0 and processed_slots >= int(limit):
                    done = True
                    break
                seen_this_run.add(key)
                processed_slots += 1
                per_feed += 1
                title = _clean_title(str(entry.get("title") or ""))
                if not title:
                    continue
                content = collect_clean.clean_markdown_content(entry_content(entry))
                channel = "rss"
                if len(content) < MIN_FEED_CONTENT:
                    try:
                        fetched = fetch_fn(link) or {}
                        content = str(fetched.get("content") or "")
                        channel = str(fetched.get("channel") or "jina")
                    except collect_fetch.BlockedError as exc:
                        message = str(exc)[:500]
                        summary["blocked"].append({"feed": feed_key, "url": link, "reason": message})
                        entries_state[key] = {
                            "status": "blocked",
                            "feed": feed_key,
                            "url": link,
                            "reason": message,
                            "collection": collection_name,
                            "fetched_at": stamp,
                        }
                        if not dry_run:
                            _append_feed_error(
                                errors_path, feed_key, link, message, now_dt, kind="blocked"
                            )
                        logger.warning("entree de flux bloquee (%s): %s", feed_key, message)
                        continue
                    except Exception as exc:
                        message = str(exc)[:500]
                        summary["errors"].append({"feed": feed_key, "url": link, "error": message})
                        if not dry_run:
                            _append_feed_error(errors_path, feed_key, link, message, now_dt)
                        logger.warning("repli contenu flux %s echoue: %s", feed_key, message)
                        continue
                block_reason = collect_fetch.detect_block_page(title, content)
                if block_reason:
                    message = f"page bloquee: {block_reason}"[:500]
                    summary["blocked"].append({"feed": feed_key, "url": link, "reason": message})
                    entries_state[key] = {
                        "status": "blocked",
                        "feed": feed_key,
                        "url": link,
                        "reason": message,
                        "collection": collection_name,
                        "fetched_at": stamp,
                    }
                    if not dry_run:
                        _append_feed_error(
                            errors_path, feed_key, link, message, now_dt, kind="blocked"
                        )
                    logger.warning("entree de flux bloquee (%s): %s", feed_key, message)
                    continue
                result = staging.add(
                    title=title,
                    content=content,
                    source_url=link,
                    domain=feed_key,
                    section="Veille IA",
                    channel=channel,
                    fetched_at=stamp,
                )
                status = result["status"]
                if status == "added":
                    summary["added"].append({
                        "feed": feed_key,
                        "url": link,
                        "path": result["path"],
                        "title": result.get("title", ""),
                        "content_hash": result["content_hash"],
                        "fingerprint": result.get("fingerprint", ""),
                        "channel": channel,
                    })
                    entries_state[key] = {
                        "status": "ok",
                        "feed": feed_key,
                        "url": link,
                        "collection": collection_name,
                        "content_hash": result["content_hash"],
                        "fetched_at": stamp,
                    }
                elif status in ("duplicate", "near_duplicate"):
                    item = {
                        "feed": feed_key,
                        "url": link,
                        "status": status,
                        "path": result.get("path", ""),
                        "reason": result.get("reason", ""),
                    }
                    summary["skipped"].append(item)
                    if status == "near_duplicate":
                        summary["near_duplicates"].append(item)
                    entries_state[key] = {
                        "status": "skipped",
                        "feed": feed_key,
                        "url": link,
                        "reason": status,
                        "path": result.get("path", ""),
                        "collection": collection_name,
                        "fetched_at": stamp,
                    }
                else:
                    message = result.get("reason") or "chunk invalide"
                    summary["errors"].append({"feed": feed_key, "url": link, "error": message})
                    if not dry_run:
                        _append_feed_error(errors_path, feed_key, link, message, now_dt)
                    logger.warning("entree de flux invalide (%s): %s", feed_key, message)

        if dry_run:
            return summary

        if summary["added"]:
            import_fn = importer
            if import_fn is None:
                import_fn = lambda stage, name: run_import_collect(
                    stage,
                    name,
                    corpus_dir=corpus_dir,
                    repo_dir=Path(corpus_repo) if corpus_repo is not None else collector.default_paths()["repo"],
                    container=container,
                    push=push,
                )
            import_result = import_fn(stage_dir, collection_name) or {}
            summary["imported"] = bool(import_result.get("ok"))
            summary["import_result"] = import_result
            if not import_result.get("ok"):
                summary["ok"] = False
                summary["error"] = str(import_result.get("error") or "import de collection echoue")
                logger.error("import de collection echoue: %s", summary["error"])
                return summary

        if global_index is not None and summary["added"]:
            for item in summary["added"]:
                fingerprint = item.get("fingerprint")
                if not fingerprint:
                    continue
                try:
                    global_index.remember(
                        f"{collection_name}/{item['path']}",
                        collection_name,
                        fingerprint,
                    )
                except Exception as exc:
                    logger.warning("mise a jour index anti-doublon echouee: %s", exc)

        collector.save_state(feed_state_path, state)
        if owns_stage:
            try:
                shutil.rmtree(stage_dir)
            except OSError as exc:
                logger.debug("nettoyage du staging impossible (%s): %s", stage_dir, exc)
        target_repo = (
            Path(corpus_repo) if corpus_repo is not None
            else collector.default_paths()["repo"]
        )
        summary["push"] = collector.push_corpus_repo(target_repo)
        return summary
    finally:
        if lock is not None:
            lock.__exit__(None, None, None)
        if write_guard is not None:
            write_guard.release()
