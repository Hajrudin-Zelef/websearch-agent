"""Collecteur d'URLs (inbox fichier -> staging valide -> corpus).

Le fichier `data/url_inbox.txt` (ou `.md`) contient des URLs, une par ligne.
Le collecteur traite les nouvelles URLs, formate des chunks valides, les
deduplique (URL + hash + quasi-doublons), puis importe la collection via
`scripts/import-collect.sh`. Les erreurs sont isolees et retentees avec backoff.
"""

from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from core.logging_setup import log_event
from sources import collect_dedup, collect_fetch, collect_window, corpus, write_lock
from sources import collect_format as fmt
from sources.collect_fetch import FetchError

logger = logging.getLogger("websearch-agent.collector")

ROOT = Path(__file__).resolve().parent.parent
_URL_RE = re.compile(r"https?://[^\s<>\"'`\)\]]+")
BACKOFF_BASE = 60.0
BACKOFF_MAX = 6 * 3600.0


class CollectError(RuntimeError):
    """Erreur bloquante du collecteur."""


class CollectorError(CollectError):
    """Erreur d'etat ou de configuration du collecteur."""


class AlreadyRunning(CollectError):
    """Une collecte est deja en cours (verrou actif)."""


class FileLock:
    """Verrou de fichier simple (O_EXCL), avec reprise d'un verrou obsolete."""

    def __init__(self, path: Path, *, stale_seconds: float = 7200.0) -> None:
        self.path = Path(path)
        self.stale_seconds = float(stale_seconds)
        self._held = False

    def __enter__(self) -> "FileLock":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(2):
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    handle.write(f"{os.getpid()} {time.time()}\n")
                self._held = True
                return self
            except FileExistsError:
                try:
                    age = time.time() - self.path.stat().st_mtime
                except FileNotFoundError:  # silent-ok: verrou libere entre-temps
                    continue
                except OSError as exc:
                    logger.warning("verrou de collecte illisible (%s): %s", self.path, exc)
                    raise AlreadyRunning("collecte deja en cours") from exc
                if age > self.stale_seconds and attempt == 0:
                    try:
                        self.path.unlink()
                    except FileNotFoundError:  # silent-ok: deja supprime
                        pass
                    except OSError as exc:
                        logger.warning("impossible de liberer le verrou obsolete: %s", exc)
                        raise AlreadyRunning("collecte deja en cours") from exc
                    continue
                raise AlreadyRunning("collecte deja en cours")
        raise AlreadyRunning("collecte deja en cours")

    def __exit__(self, exc_type, exc, tb) -> None:
        if not self._held:
            return
        self._held = False
        try:
            self.path.unlink()
        except FileNotFoundError:
            logger.debug("verrou deja libere: %s", self.path)
        except OSError as exc:
            logger.warning("impossible de liberer le verrou %s: %s", self.path, exc)


def extract_inbox_urls(text: str) -> list[str]:
    """Extrait les URLs (texte ou Markdown liste), lignes # ignorees, dedup canonical."""
    seen: set[str] = set()
    urls: list[str] = []
    for line in (text or "").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        for raw in _URL_RE.findall(line):
            cleaned = raw.rstrip(".,;:!?")
            if not cleaned:
                continue
            try:
                key = fmt.canonical_url(cleaned)
            except ValueError:  # silent-ok: URL invalide gardee telle quelle
                key = cleaned
            if key in seen:
                continue
            seen.add(key)
            urls.append(cleaned)
    return urls


def remove_inbox_urls(text: str, done_urls: set[str]) -> str:
    """Retire du fichier les lignes dont toutes les URLs ont ete traitees."""
    done_keys: set[str] = set()
    for url in done_urls:
        try:
            done_keys.add(fmt.canonical_url(url))
        except ValueError:  # silent-ok: URL invalide gardee telle quelle
            done_keys.add(url.strip())
    kept: list[str] = []
    for line in (text or "").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            kept.append(line)
            continue
        urls = [u.rstrip(".,;:!?") for u in _URL_RE.findall(line)]
        if not urls:
            kept.append(line)
            continue
        remaining = []
        for url in urls:
            try:
                key = fmt.canonical_url(url)
            except ValueError:  # silent-ok: URL invalide gardee telle quelle
                key = url
            if key not in done_keys:
                remaining.append(url)
        if remaining:
            kept.append(line)
    result = "\n".join(kept)
    if result and (text or "").endswith("\n"):
        result += "\n"
    return result


def load_state(path: Path, *, key: str = "urls") -> dict:
    """Charge l'etat JSON. Un etat corrompu leve CollectorError."""
    path = Path(path)
    if not path.is_file():
        return {key: {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CollectorError(f"etat illisible: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get(key), dict):
        raise CollectorError(f"etat invalide (cle '{key}' attendue)")
    return data


def _atomic_write_text(path: Path, text: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError as exc:
            logger.debug("nettoyage fichier temporaire impossible (%s): %s", tmp, exc)
        raise


def save_state(path: Path, state: dict) -> None:
    _atomic_write_text(Path(path), json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def _append_error(
    path: Path,
    url: str,
    error: str,
    attempts: int,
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
            "url": url,
            "error": error[:500],
            "attempt": attempts,
        },
        ensure_ascii=False,
    )
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def backoff_seconds(attempts: int) -> float:
    return min(BACKOFF_MAX, BACKOFF_BASE * (2 ** max(0, attempts - 1)))


def _canonical_key(url: str) -> str:
    try:
        return fmt.canonical_url(url)
    except ValueError:  # silent-ok: URL invalide gardee telle quelle
        return (url or "").strip()


class CollectionStaging:
    """Staging d'une collection : dedup, formatage, validation, ecriture locale."""

    def __init__(
        self,
        root: Path,
        collection: str,
        *,
        existing_collection_dir: Path | None = None,
        now: datetime | None = None,
        global_index: collect_dedup.GlobalDedupIndex | None = None,
    ) -> None:
        self.root = Path(root)
        self.collection = collection
        self.now = now or datetime.now(timezone.utc)
        self._hashes: dict[str, str] = {}
        self._rels: set[str] = set()
        self._docs: list[dict[str, str]] = []
        self._global_index = global_index
        self._load_existing(existing_collection_dir)

    def _load_existing(self, folder: Path | None) -> None:
        if folder is None or not Path(folder).is_dir():
            return
        for path in sorted(Path(folder).rglob("*.md")):
            if path.name in ("INDEX.md", "NOTES.md"):
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                logger.warning("chunk existant illisible (%s): %s", path, exc)
                continue
            parsed = corpus.parse_chunk(text)
            if not parsed["title"] or not parsed["body"]:
                continue
            rel = str(path.relative_to(folder)).replace(os.sep, "/")
            match = re.search(r'^content_hash:\s*"?([0-9a-f]{64})"?\s*$', text, re.MULTILINE)
            digest = match.group(1) if match else fmt.content_hash(parsed["body"])
            self._hashes.setdefault(digest, rel)
            self._rels.add(rel)
            self._docs.append({"path": rel, "title": parsed["title"], "body": parsed["body"]})

    def add(
        self,
        *,
        title: str,
        content: str,
        source_url: str,
        domain: str,
        section: str,
        channel: str = "jina",
        keywords: list[str] | None = None,
        fetched_at: str | None = None,
    ) -> dict:
        digest = fmt.content_hash(content)
        if digest in self._hashes:
            return {
                "status": "duplicate",
                "path": self._hashes[digest],
                "content_hash": digest,
                "reason": "contenu deja present",
            }
        stamp = fetched_at or self.now.strftime("%Y-%m-%dT%H:%M:%SZ")
        text = fmt.build_chunk_markdown(
            collection=self.collection,
            title=title,
            content=content,
            source_url=source_url,
            channel=channel,
            fetched_at=stamp,
            domain=domain,
            section=section,
            keywords=keywords,
        )
        ok, reason = fmt.validate_chunk_markdown(text)
        if not ok:
            return {"status": "invalid", "path": "", "content_hash": digest, "reason": reason}
        parsed = corpus.parse_chunk(text)
        fingerprint = collect_dedup.content_fingerprint(parsed["body"])
        if self._global_index is not None:
            matches = self._global_index.lookup(fingerprint)
            if matches:
                match = matches[0]
                self._hashes.setdefault(digest, str(match.get("path") or ""))
                return {
                    "status": "duplicate",
                    "path": str(match.get("path") or ""),
                    "content_hash": digest,
                    "fingerprint": fingerprint,
                    "reason": f"doublon global: {match.get('path', '')}",
                }
        for doc in self._docs:
            if fmt.is_near_duplicate(parsed["title"], parsed["body"], doc["title"], doc["body"]):
                return {
                    "status": "near_duplicate",
                    "path": doc["path"],
                    "content_hash": digest,
                    "fingerprint": fingerprint,
                    "reason": "quasi-doublon",
                }
        domain_slug = fmt.slugify(domain or section or "general")
        title_slug = fmt.slugify(parsed["title"])
        suffix = 1
        rel = f"{domain_slug}/{title_slug}.md"
        while rel in self._rels:
            suffix += 1
            rel = f"{domain_slug}/{title_slug}-{suffix}.md"
        if suffix > 1:
            new_id = f"{fmt.slugify(self.collection)}/{domain_slug}/{title_slug}-{suffix}"
            text = re.sub(r"^id: .*$", f"id: {json.dumps(new_id, ensure_ascii=False)}", text, count=1, flags=re.MULTILINE)
        target = self.root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        self._hashes[digest] = rel
        self._rels.add(rel)
        self._docs.append({"path": rel, "title": parsed["title"], "body": parsed["body"]})
        return {
            "status": "added",
            "path": rel,
            "content_hash": digest,
            "fingerprint": fingerprint,
            "title": parsed["title"],
            "channel": channel,
        }


def default_paths() -> dict[str, Path]:
    """Chemins par defaut, surcharges par variables d'environnement."""
    data_dir = Path(os.getenv("COLLECT_DATA_DIR") or (ROOT / "data"))
    corpus_dir = Path(os.getenv("CORPUS_DIR") or os.getenv("CORPUS_HOST_DIR") or (ROOT / "corpus"))
    repo_dir = Path(os.getenv("CORPUS_REPO") or (ROOT / "corpus-repo"))
    return {
        "data_dir": data_dir,
        "inbox": Path(os.getenv("URL_INBOX_PATH") or (data_dir / "url_inbox.txt")),
        "state": Path(os.getenv("URL_STATE_PATH") or (data_dir / "url_state.json")),
        "errors": Path(os.getenv("URL_ERRORS_PATH") or (data_dir / "url_errors.jsonl")),
        "feed_state": Path(os.getenv("FEED_STATE_PATH") or (data_dir / "feed_seen.json")),
        "feed_errors": Path(os.getenv("FEED_ERRORS_PATH") or (data_dir / "feed_errors.jsonl")),
        "dedup_db": Path(os.getenv("COLLECT_DEDUP_DB") or (data_dir / "collect_dedup.sqlite")),
        "corpus_index": Path(os.getenv("CORPUS_INDEX_PATH") or (data_dir / "corpus.sqlite")),
        "lock": Path(os.getenv("COLLECT_LOCK_PATH") or (data_dir / "collect.lock")),
        "write_lock": write_lock.default_path(data_dir),
        "corpus": corpus_dir,
        "repo": repo_dir,
    }


def _auto_fr_labels_after_import(collection: str | None = None) -> dict:
    """Charge le script d'etiquetage FR et execute l'accroche post-import."""
    import importlib.util

    script = ROOT / "scripts" / "auto_fr_labels.py"
    spec = importlib.util.spec_from_file_location("auto_fr_labels_runtime", script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"script d'etiquetage FR introuvable: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.after_import(collection=collection)


def _maybe_run_fr_labels_after_import(collection: str | None = None) -> dict | None:
    """Etiquetage FR apres import, uniquement si NWS_FR_LABELS_AUTO est actif."""
    if os.getenv("NWS_FR_LABELS_AUTO", "").strip().lower() not in (
        "1", "true", "yes", "on",
    ):
        return None
    try:
        return _auto_fr_labels_after_import(collection=collection)
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        logger.warning("etiquetage FR automatique impossible: %s", error)
        return {"ok": False, "error": error}


def run_import_collect(
    staging_dir: Path,
    collection: str,
    *,
    corpus_dir: Path,
    repo_dir: Path,
    container: str = "websearch-agent",
    push: bool = False,
    trigger_fr_labels: bool = True,
) -> dict:
    """Appelle `scripts/import-collect.sh` (copie, commit/tag, reindexation)."""
    script = ROOT / "scripts" / "import-collect.sh"
    env = os.environ.copy()
    env["CORPUS_DIR"] = str(corpus_dir)
    env["CORPUS_REPO"] = str(repo_dir)
    env["RAG_CONTAINER"] = container
    try:
        proc = subprocess.run(
            ["bash", str(script), str(staging_dir), collection],
            capture_output=True,
            text=True,
            timeout=900,
            env=env,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        logger.error("import de collection impossible: %s", exc)
        return {"ok": False, "error": str(exc)}
    result: dict = {
        "ok": proc.returncode == 0,
        "stdout": (proc.stdout or "")[-4000:],
        "stderr": (proc.stderr or "")[-4000:],
    }
    if not result["ok"]:
        result["error"] = (proc.stderr or proc.stdout or "import-collect a echoue").strip()[-500:]
        return result
    if push and (Path(repo_dir) / ".git").is_dir():
        try:
            pushed = subprocess.run(
                ["git", "-C", str(repo_dir), "push", "origin", "HEAD", "--tags"],
                capture_output=True,
                text=True,
                timeout=120,
            )
            result["push_ok"] = pushed.returncode == 0
            if pushed.returncode != 0:
                result["push_error"] = (pushed.stderr or "")[-500:]
                logger.warning("push du depot corpus echoue: %s", result["push_error"])
        except (OSError, subprocess.SubprocessError) as exc:
            result["push_ok"] = False
            result["push_error"] = str(exc)
            logger.warning("push du depot corpus echoue: %s", exc)
    fr_labels = (
        _maybe_run_fr_labels_after_import(collection)
        if trigger_fr_labels else None
    )
    if fr_labels is not None:
        result["fr_labels"] = fr_labels
    return result


def _sanitize_git_error(text: str) -> str:
    value = str(text or "")
    value = re.sub(r"(https?://)[^@\s/]+@", r"\1***@", value)
    value = re.sub(r"(?:gh[pousr]_[A-Za-z0-9_]+|github_pat_[A-Za-z0-9_]+)", "***", value)
    return value.strip()[:500]


def push_corpus_repo(repo_dir: Path, *, timeout: float = 120.0) -> dict:
    """Pousse les commits locaux de corpus vers origin/main, sans jamais forcer.

    Ne leve jamais : un echec est journalise et retourne ``ok=False`` afin que
    l'import reste considere comme reussi et que le prochain passage reessaie.
    """
    repo = Path(repo_dir)
    if not (repo / ".git").exists():
        return {"ok": True, "status": "skipped", "ahead": 0, "error": ""}
    env = os.environ.copy()
    try:
        count = subprocess.run(
            ["git", "-C", str(repo), "rev-list", "--count", "origin/main..HEAD"],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        error = _sanitize_git_error(str(exc))
        logger.error("comptage des commits locaux impossible (%s): %s", repo, error)
        log_event(
            logger, "corpus.push", level=logging.ERROR,
            msg="push corpus impossible", repo=str(repo), ahead=0, error=error,
        )
        return {"ok": False, "status": "error", "ahead": 0, "error": error}
    if count.returncode != 0:
        error = _sanitize_git_error(
            count.stderr or count.stdout or f"git rev-list code {count.returncode}"
        )
        logger.error("comptage des commits locaux echoue (%s): %s", repo, error)
        log_event(
            logger, "corpus.push", level=logging.ERROR,
            msg="push corpus impossible", repo=str(repo), ahead=0, error=error,
        )
        return {"ok": False, "status": "error", "ahead": 0, "error": error}
    try:
        ahead = int((count.stdout or "0").strip() or "0")
    except ValueError:
        error = "nombre de commits locaux illisible"
        logger.error("comptage des commits locaux illisible (%s)", repo)
        log_event(
            logger, "corpus.push", level=logging.ERROR,
            msg="push corpus impossible", repo=str(repo), ahead=0, error=error,
        )
        return {"ok": False, "status": "error", "ahead": 0, "error": error}
    if ahead <= 0:
        return {"ok": True, "status": "skipped", "ahead": 0, "error": ""}
    try:
        pushed = subprocess.run(
            ["git", "-C", str(repo), "push", "origin", "HEAD:main", "--tags"],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=env,
        )
    except subprocess.TimeoutExpired as exc:
        error = _sanitize_git_error(f"timeout apres {timeout:g}s: {exc}")
        logger.error("push corpus echoue (%s): %s", repo, error)
        log_event(
            logger, "corpus.push", level=logging.ERROR,
            msg="push corpus echoue", repo=str(repo), ahead=ahead, error=error,
        )
        return {"ok": False, "status": "error", "ahead": ahead, "error": error}
    except (OSError, subprocess.SubprocessError) as exc:
        error = _sanitize_git_error(str(exc))
        logger.error("push corpus echoue (%s): %s", repo, error)
        log_event(
            logger, "corpus.push", level=logging.ERROR,
            msg="push corpus echoue", repo=str(repo), ahead=ahead, error=error,
        )
        return {"ok": False, "status": "error", "ahead": ahead, "error": error}
    if pushed.returncode != 0:
        error = _sanitize_git_error(
            pushed.stderr or pushed.stdout or f"git push code {pushed.returncode}"
        )
        logger.error("push corpus echoue (%s): %s", repo, error)
        log_event(
            logger, "corpus.push", level=logging.ERROR,
            msg="push corpus echoue", repo=str(repo), ahead=ahead, error=error,
        )
        return {"ok": False, "status": "error", "ahead": ahead, "error": error}
    log_event(
        logger, "corpus.push", level=logging.INFO,
        msg="corpus pousse", repo=str(repo), ahead=ahead,
    )
    logger.info("push corpus OK (%s): %d commit(s)", repo, ahead)
    return {"ok": True, "status": "ok", "ahead": ahead, "error": ""}


def _state_skip(entry: dict | None, *, now_ts: float, ignore_backoff: bool) -> bool:
    if not isinstance(entry, dict):
        return False
    status = entry.get("status")
    if status in ("ok", "skipped", "blocked"):
        return True
    if status == "error" and not ignore_backoff:
        try:
            return float(entry.get("next_retry_at") or 0) > now_ts
        except (TypeError, ValueError):
            logger.debug("next_retry_at illisible pour une URL, nouvelle tentative")
            return False
    return False


def collect_urls(
    *,
    inbox_path: Path,
    corpus_dir: Path,
    state_path: Path,
    errors_path: Path,
    lock_path: Path,
    write_lock_path: Path | None = None,
    write_lock_timeout: float = 1800.0,
    corpus_repo: Path | None = None,
    staging_root: Path | None = None,
    collection: str | None = None,
    dry_run: bool = False,
    ignore_backoff: bool = False,
    ignore_window: bool = False,
    dedup_db_path: Path | None = None,
    corpus_index_path: Path | None = None,
    limit: int | None = None,
    fetcher=None,
    importer=None,
    container: str = "websearch-agent",
    push: bool = False,
    now: datetime | None = None,
) -> dict:
    """Traite l'inbox d'URLs : fetch, formatage, staging, import, etat."""
    now_dt = now or datetime.now(timezone.utc)
    now_ts = now_dt.timestamp()
    stamp = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    collection_name = collection or f"collect-{now_dt:%y%m%d}-urls"
    inbox_path = Path(inbox_path)
    corpus_dir = Path(corpus_dir)
    state_path = Path(state_path)
    errors_path = Path(errors_path)
    lock_path = Path(lock_path)
    target_repo = Path(corpus_repo) if corpus_repo is not None else default_paths()["repo"]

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
            logger.info("collecte URLs hors fenetre (%s)", window["local_time"])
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
            raise CollectorError(message) from exc
        if not acquired:
            message = (
                f"verrou d'ecriture corpus occupe ({write_path}) "
                f"apres {write_lock_timeout:g}s"
            )
            logger.error(message)
            raise CollectorError(message)

    lock = None if dry_run else FileLock(lock_path)
    if lock is not None:
        try:
            lock.__enter__()
        except AlreadyRunning:
            if write_guard is not None:
                write_guard.release()
            logger.info("collecte deja en cours, run ignore")
            summary.update({"skipped": True, "reason": "already_running", "ok": True})
            return summary
    try:
        if not inbox_path.is_file():
            if not dry_run:
                summary["push"] = push_corpus_repo(target_repo)
            summary.update({"skipped": True, "reason": "inbox_absente", "ok": True})
            return summary
        inbox_text = inbox_path.read_text(encoding="utf-8", errors="replace")
        raw_urls = extract_inbox_urls(inbox_text)
        state = load_state(state_path)
        urls_state: dict = state.setdefault("urls", {})
        pending: list[str] = []
        seen_pending: set[str] = set()
        for url in raw_urls:
            key = _canonical_key(url)
            if key in seen_pending:
                continue
            if _state_skip(urls_state.get(key), now_ts=now_ts, ignore_backoff=ignore_backoff):
                continue
            seen_pending.add(key)
            pending.append(url)
        if limit is not None and limit > 0:
            pending = pending[: int(limit)]

        global_index = None
        if dedup_db_path is not None and pending:
            try:
                global_index = collect_dedup.GlobalDedupIndex(Path(dedup_db_path))
                summary["dedup_sync"] = global_index.sync_from_corpus(
                    Path(corpus_index_path) if corpus_index_path is not None else None,
                    corpus_dir=corpus_dir,
                )
            except Exception as exc:
                logger.warning("index anti-doublon global indisponible: %s", exc)
                global_index = None

        owns_stage = staging_root is None
        stage_dir = Path(staging_root) if staging_root is not None else Path(tempfile.mkdtemp(prefix="collect-urls-"))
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
        done_urls: set[str] = set()

        for url in pending:
            key = _canonical_key(url)
            host = "web"
            try:
                parsed_host = urlsplit(url).hostname
                if parsed_host:
                    host = parsed_host
                fetched = fetch_fn(url) or {}
                title = str(fetched.get("title") or "")
                content = str(fetched.get("content") or "")
                channel = str(fetched.get("channel") or "jina")
                result = staging.add(
                    title=title,
                    content=content,
                    source_url=url,
                    domain=fmt.slugify(host),
                    section="Collecte URLs",
                    channel=channel,
                    fetched_at=stamp,
                )
                status = result["status"]
                if status == "added":
                    summary["added"].append({
                        "url": url,
                        "path": result["path"],
                        "title": result.get("title", ""),
                        "content_hash": result["content_hash"],
                        "fingerprint": result.get("fingerprint", ""),
                    })
                    done_urls.add(url)
                    urls_state[key] = {
                        "status": "ok",
                        "collection": collection_name,
                        "content_hash": result["content_hash"],
                        "fetched_at": stamp,
                        "attempts": 0,
                        "next_retry_at": 0,
                    }
                elif status in ("duplicate", "near_duplicate"):
                    item = {
                        "url": url,
                        "status": status,
                        "path": result.get("path", ""),
                        "reason": result.get("reason", ""),
                    }
                    summary["skipped"].append(item)
                    if status == "near_duplicate":
                        summary["near_duplicates"].append(item)
                    done_urls.add(url)
                    urls_state[key] = {
                        "status": "skipped",
                        "reason": status,
                        "path": result.get("path", ""),
                        "collection": collection_name,
                        "fetched_at": stamp,
                        "attempts": 0,
                        "next_retry_at": 0,
                    }
                else:
                    raise FetchError(result.get("reason") or "chunk invalide")
            except collect_fetch.BlockedError as exc:
                message = str(exc)[:500]
                done_urls.add(url)
                urls_state[key] = {
                    "status": "blocked",
                    "reason": message,
                    "collection": collection_name,
                    "fetched_at": stamp,
                    "attempts": 0,
                    "next_retry_at": 0,
                }
                summary["blocked"].append({"url": url, "reason": message})
                if not dry_run:
                    _append_error(errors_path, url, message, 1, now_dt, kind="blocked")
                logger.warning("URL bloquee ignoree (%s): %s", host, message)
            except Exception as exc:
                message = str(exc)[:500]
                previous = urls_state.get(key)
                attempts = 1
                if isinstance(previous, dict) and previous.get("status") == "error":
                    try:
                        attempts = int(previous.get("attempts") or 0) + 1
                    except (TypeError, ValueError):  # silent-ok: compteur illisible, retente
                        attempts = 1
                next_retry = now_ts + backoff_seconds(attempts)
                urls_state[key] = {
                    "status": "error",
                    "attempts": attempts,
                    "next_retry_at": next_retry,
                    "last_error": message,
                    "collection": collection_name,
                    "fetched_at": stamp,
                }
                summary["errors"].append({"url": url, "error": message, "attempts": attempts})
                if not dry_run:
                    _append_error(errors_path, url, message, attempts, now_dt)
                logger.warning("collecte URL echouee (%s): %s", host, message)

        if dry_run:
            return summary

        if summary["added"]:
            import_fn = importer
            if import_fn is None:
                import_fn = lambda stage, name: run_import_collect(
                    stage,
                    name,
                    corpus_dir=corpus_dir,
                    repo_dir=Path(corpus_repo) if corpus_repo is not None else default_paths()["repo"],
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

        save_state(state_path, state)
        processed_urls = {
            u for u in raw_urls
            if (urls_state.get(_canonical_key(u)) or {}).get("status")
            in ("ok", "skipped", "blocked")
        }
        if processed_urls:
            _atomic_write_text(inbox_path, remove_inbox_urls(inbox_text, processed_urls))
        if owns_stage:
            try:
                import shutil

                shutil.rmtree(stage_dir)
            except OSError as exc:
                logger.debug("nettoyage du staging impossible (%s): %s", stage_dir, exc)
        summary["push"] = push_corpus_repo(target_repo)
        return summary
    finally:
        if lock is not None:
            lock.__exit__(None, None, None)
        if write_guard is not None:
            write_guard.release()
