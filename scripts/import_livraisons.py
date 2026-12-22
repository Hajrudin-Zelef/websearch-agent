#!/usr/bin/env python3
"""Import quotidien des livraisons Muse depuis `nws-livraisons`.

Le depot est lu uniquement (`git pull --ff-only`, jamais de push). Chaque
dossier `livraisons/AAAAMMJJ/` non encore importe est verifie (archive .tar
et son .sha256), extrait dans un staging, valide (frontmatter minimal, corps
suffisant), dedoublonne avec l'index global, importe dans une collection
dediee via `scripts/import-collect.sh`, puis etiquete en FR via le circuit
automatique. Toute erreur est journalisee sans marquer le dossier importe.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.logging_setup import configure_logging, log_event  # noqa: E402
from sources import collect_dedup  # noqa: E402
from sources import collect_format as fmt  # noqa: E402
from sources import collector  # noqa: E402
from sources import corpus  # noqa: E402
from sources import write_lock  # noqa: E402

logger = logging.getLogger("websearch-agent.corpus")

DEFAULT_LIVRAISONS_REPO = ROOT.parent / "nws-livraisons"
ARCHIVE_SUFFIXES = (".tar.gz", ".tgz", ".tar")
DATE_DIR_RE = re.compile(r"^\d{8}(?:-[A-Za-z0-9][A-Za-z0-9_-]*)?$")
_FM_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)
_SHA_RE = re.compile(r"^([0-9a-fA-F]{64})(?:\s|$)")


class LivraisonError(RuntimeError):
    """Erreur bloquante pour un dossier de livraison (aucun import)."""


def _now_iso(now: datetime | None = None) -> str:
    value = now or datetime.now(timezone.utc)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_expected_sha(sidecar: Path) -> str:
    try:
        text = sidecar.read_text(encoding="utf-8", errors="strict").strip()
    except (OSError, UnicodeDecodeError) as exc:
        raise LivraisonError(f"sha256 illisible ({sidecar.name}): {exc}") from exc
    match = _SHA_RE.match(text)
    if not match:
        raise LivraisonError(f"sha256 invalide dans {sidecar.name}")
    return match.group(1).lower()


def verify_archive_sha256(archive: Path) -> dict[str, str]:
    """Verifie une archive contre son fichier `.sha256` adjacent."""
    archive = Path(archive)
    sidecar = archive.with_name(archive.name + ".sha256")
    if not sidecar.is_file():
        raise LivraisonError(f"sha256 absent pour {archive.name}")
    expected = _read_expected_sha(sidecar)
    actual = _sha256_file(archive).lower()
    if expected != actual:
        raise LivraisonError(
            f"sha256 invalide pour {archive.name} (attendu {expected[:12]}…, "
            f"obtenu {actual[:12]}…)"
        )
    return {"name": archive.name, "sha256": expected}


def _list_archives(folder: Path) -> list[Path]:
    if not folder.is_dir():
        raise LivraisonError(f"dossier introuvable: {folder}")
    return [
        path
        for path in sorted(folder.iterdir(), key=lambda item: item.name)
        if path.is_file() and path.name.endswith(ARCHIVE_SUFFIXES)
    ]


def _manifest_candidates(folder: Path) -> tuple[list[tuple[str, Path]], dict[str, Any]]:
    manifest_path = folder / "manifest.json"
    if not manifest_path.is_file():
        raise LivraisonError(
            "dossier vide (ni archive .tar ni manifest.json)"
        )
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise LivraisonError(f"manifest.json illisible: {exc}") from exc
    if not isinstance(data, dict):
        raise LivraisonError("manifest.json invalide (objet attendu)")
    articles = data.get("articles")
    if not isinstance(articles, list) or not articles:
        raise LivraisonError("dossier vide (manifest.json sans article)")
    candidates: list[tuple[str, Path]] = []
    seen: set[str] = set()
    for index, entry in enumerate(articles, start=1):
        if not isinstance(entry, dict):
            raise LivraisonError(f"article manifeste #{index} invalide")
        rel = str(entry.get("chemin") or entry.get("path") or "").strip()
        rel = rel.replace("\\", "/")
        if not rel:
            raise LivraisonError(f"article manifeste #{index} sans chemin")
        if rel in seen:
            raise LivraisonError(f"chemin duplique dans manifest.json: {rel}")
        seen.add(rel)
        if not rel.endswith(".md"):
            raise LivraisonError(f"article manifeste non .md: {rel}")
        target = _safe_member_target(folder, rel)
        if not target.is_file():
            raise LivraisonError(f"article manifeste introuvable: {rel}")
        expected = str(entry.get("sha256") or "").strip().lower()
        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise LivraisonError(f"sha256 invalide dans manifest.json pour {rel}")
        actual = _sha256_file(target).lower()
        if expected != actual:
            raise LivraisonError(
                f"sha256 invalide pour {rel} (attendu {expected[:12]}…, "
                f"obtenu {actual[:12]}…)"
            )
        candidates.append((rel, target))
    manifest_info = {
        "sha256": _sha256_file(manifest_path).lower(),
        "articles": len(candidates),
    }
    return candidates, manifest_info


def _safe_member_target(dest: Path, name: str) -> Path:
    raw = (name or "").replace("\\", "/")
    posix = PurePosixPath(raw)
    if not raw or raw.startswith("/") or any(part == ".." for part in posix.parts):
        raise LivraisonError(f"chemin d'archive interdit: {name!r}")
    target = (dest / raw).resolve()
    root = dest.resolve()
    if target != root and root not in target.parents:
        raise LivraisonError(f"chemin d'archive hors staging: {name!r}")
    return target


def safe_extract_tar(archive: Path, dest: Path) -> None:
    """Extrait une archive sans lien, chemin absolu ni remontee."""
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(archive, "r:*") as tar:
            for member in tar.getmembers():
                if member.issym() or member.islnk() or member.isdev():
                    raise LivraisonError(
                        f"archive refusee ({archive.name}): membre special "
                        f"{member.name!r}"
                    )
                target = _safe_member_target(dest, member.name)
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                if not member.isfile():
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                source = tar.extractfile(member)
                if source is None:
                    raise LivraisonError(
                        f"archive illisible ({archive.name}): {member.name!r}"
                    )
                with source, target.open("wb") as handle:
                    shutil.copyfileobj(source, handle)
    except LivraisonError:
        raise
    except (OSError, tarfile.TarError) as exc:
        raise LivraisonError(f"archive illisible ({archive.name}): {exc}") from exc


def validate_delivery_chunk(text: str) -> tuple[bool, str]:
    """Validation livraison : frontmatter, titre, mots-cles, corps indexable."""
    if not _FM_RE.match(text or ""):
        return False, "frontmatter absent"
    parsed = corpus.parse_chunk(text)
    if not str(parsed.get("title") or "").strip():
        return False, "titre absent"
    if not str(parsed.get("keywords") or "").strip():
        return False, "mots-cles absents"
    if len(str(parsed.get("body") or "").strip()) < fmt.MIN_BODY_CHARS:
        return False, f"corps trop court (< {fmt.MIN_BODY_CHARS} caracteres)"
    return True, ""


def _archive_strip_roots(archive: Path, collection: str) -> set[str]:
    stems = {collection}
    name = archive.name
    for suffix in ARCHIVE_SUFFIXES:
        if name.endswith(suffix):
            stems.add(name[: -len(suffix)])
            break
    return stems


def _archive_candidates(
    archive: Path, extraction_root: Path, collection: str
) -> list[tuple[str, Path]]:
    dest = extraction_root / hashlib.sha256(archive.name.encode("utf-8")).hexdigest()[:16]
    safe_extract_tar(archive, dest)
    files = [
        path
        for path in sorted(dest.rglob("*.md"))
        if path.name not in ("INDEX.md", "NOTES.md")
    ]
    if not files:
        raise LivraisonError(f"archive vide ({archive.name}): aucun chunk .md")
    rels = [path.relative_to(dest) for path in files]
    strip_root = ""
    first_parts = [rel.parts[0] for rel in rels if len(rel.parts) > 1]
    if first_parts and len(first_parts) == len(rels) and len(set(first_parts)) == 1:
        candidate = first_parts[0]
        if candidate in _archive_strip_roots(archive, collection):
            strip_root = candidate
    candidates: list[tuple[str, Path]] = []
    for path, rel in zip(files, rels):
        if strip_root:
            rel = rel.relative_to(strip_root)
        candidates.append((str(rel).replace(os.sep, "/"), path))
    return candidates


def _load_state(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {"imported": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise LivraisonError(f"etat livraisons illisible ({path.name}): {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("imported"), dict):
        raise LivraisonError("etat livraisons invalide (cle imported attendue)")
    return data


def _save_state(path: Path, state: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError as exc:
            logger.debug("nettoyage etat livraisons impossible: %s", exc)
        raise


def _git_pull(repo_dir: Path) -> dict[str, Any]:
    repo_dir = Path(repo_dir)
    if not repo_dir.is_dir():
        return {"ok": False, "error": f"depot introuvable: {repo_dir}"}
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_dir), "pull", "--ff-only"],
            capture_output=True,
            text=True,
            timeout=180,
            env=os.environ.copy(),
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {"ok": False, "error": f"git pull impossible: {exc}"}
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "git pull echoue").strip()[-500:]
        return {"ok": False, "error": detail}
    return {"ok": True, "stdout": (proc.stdout or "")[-1000:]}


def _default_importer(
    stage_dir: Path,
    collection: str,
    *,
    corpus_dir: Path,
    repo_dir: Path,
    container: str,
) -> dict[str, Any]:
    return collector.run_import_collect(
        stage_dir,
        collection,
        corpus_dir=corpus_dir,
        repo_dir=repo_dir,
        container=container,
        push=False,
        trigger_fr_labels=False,
    )


def _default_labeler(collection: str) -> dict[str, Any]:
    result = collector._maybe_run_fr_labels_after_import(collection)
    if result is None:
        return {"ok": True, "skipped_reason": "fr_labels_desactive"}
    return result


def _trim_fr_labels(result: Any) -> dict[str, Any] | None:
    if not isinstance(result, dict):
        return None
    keys = (
        "ok", "collection", "selected", "attempted", "labeled", "rejected",
        "opencode_weekly_percent", "skipped_reason", "error",
    )
    return {key: result.get(key) for key in keys if key in result}


def _prepare_delivery(
    folder: Path,
    *,
    collection: str,
    staging_dir: Path,
    dedup_index: collect_dedup.GlobalDedupIndex,
) -> dict[str, Any]:
    archives = _list_archives(folder)
    archive_infos: list[dict[str, str]] = []
    manifest_info: dict[str, Any] | None = None
    extraction_root = staging_dir.parent / "extracted"
    extraction_root.mkdir(parents=True, exist_ok=True)
    candidates: list[tuple[str, Path]] = []
    if archives:
        archive_infos = [verify_archive_sha256(archive) for archive in archives]
        for archive in archives:
            candidates.extend(
                _archive_candidates(archive, extraction_root, collection)
            )
    else:
        candidates, manifest_info = _manifest_candidates(folder)
    seen_paths: set[str] = set()
    deduped_candidates: list[tuple[str, Path]] = []
    for rel, path in candidates:
        if rel in seen_paths:
            raise LivraisonError(f"chemin duplique dans les archives: {rel}")
        seen_paths.add(rel)
        deduped_candidates.append((rel, path))
    candidates = deduped_candidates
    if not candidates:
        raise LivraisonError("dossier vide (aucun chunk .md)")

    validated: list[tuple[str, str, dict[str, Any]]] = []
    for rel, path in sorted(candidates, key=lambda item: item[0]):
        try:
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError) as exc:
            raise LivraisonError(f"chunk illisible {rel}: {exc}") from exc
        ok, reason = validate_delivery_chunk(text)
        if not ok:
            raise LivraisonError(f"chunk invalide {rel}: {reason}")
        parsed = corpus.parse_chunk(text)
        validated.append((rel, text, parsed))

    kept: list[tuple[str, str, str]] = []
    duplicates: list[str] = []
    seen_fingerprints: set[str] = set()
    for rel, text, parsed in validated:
        fingerprint = collect_dedup.content_fingerprint(
            str(parsed.get("body") or "")
        )
        if fingerprint in seen_fingerprints or dedup_index.lookup(fingerprint):
            duplicates.append(rel)
            continue
        seen_fingerprints.add(fingerprint)
        kept.append((rel, text, fingerprint))
    return {
        "archives": archive_infos,
        "manifest": manifest_info,
        "format": "manifest" if manifest_info is not None else "tar",
        "kept": kept,
        "duplicates": duplicates,
    }


def _make_log_fields(
    *,
    status: str,
    folder: str,
    collection: str = "",
    added: int = 0,
    duplicates: int = 0,
    archives: int = 0,
    delivery_format: str = "",
    manifest_articles: int = 0,
    fr_labels: dict[str, Any] | None = None,
    error: str = "",
    reason: str = "",
) -> dict[str, Any]:
    fr_ok = fr_labels.get("ok") if isinstance(fr_labels, dict) else None
    fields: dict[str, Any] = {
        "status": status,
        "folder": folder,
        "collection": collection,
        "added": added,
        "duplicates": duplicates,
        "archives": archives,
        "fr_labels_ok": fr_ok,
    }
    if delivery_format:
        fields["format"] = delivery_format
    if manifest_articles:
        fields["manifest_articles"] = manifest_articles
    if isinstance(fr_labels, dict):
        if "labeled" in fr_labels:
            fields["fr_labeled"] = fr_labels.get("labeled")
        if "rejected" in fr_labels:
            fields["fr_rejected"] = fr_labels.get("rejected")
        if fr_labels.get("error"):
            fields["fr_labels_error"] = str(fr_labels.get("error"))[:500]
    if error:
        fields["error"] = error[:500]
    if reason:
        fields["reason"] = reason[:200]
    return fields


def _run_livraisons_unlocked(
    *,
    repo_dir: Path | None = None,
    state_path: Path | None = None,
    data_dir: Path | None = None,
    corpus_dir: Path | None = None,
    corpus_repo: Path | None = None,
    dedup_db_path: Path | None = None,
    corpus_index_path: Path | None = None,
    container: str = "websearch-agent",
    puller: Callable[[Path], dict[str, Any]] | None = None,
    importer: Callable[[Path, str], dict[str, Any]] | None = None,
    labeler: Callable[[str], dict[str, Any]] | None = None,
    now: datetime | None = None,
    dry_run: bool = False,
    pull: bool = True,
) -> dict[str, Any]:
    """Traite les nouveaux dossiers de livraison. Fail-open par dossier."""
    paths = collector.default_paths()
    repo_dir = Path(repo_dir or os.getenv("LIVRAISONS_REPO") or DEFAULT_LIVRAISONS_REPO)
    data_dir = Path(data_dir or paths["data_dir"])
    state_path = Path(
        state_path or os.getenv("LIVRAISONS_STATE_PATH")
        or (data_dir / "livraisons-state.json")
    )
    corpus_dir = Path(corpus_dir or paths["corpus"])
    corpus_repo = Path(corpus_repo or paths["repo"])
    dedup_db_path = Path(dedup_db_path or paths["dedup_db"])
    corpus_index_path = Path(corpus_index_path or paths["corpus_index"])
    pull_fn = puller or _git_pull
    label_fn = labeler or _default_labeler
    summary: dict[str, Any] = {
        "ok": True,
        "pulled": False,
        "processed": [],
        "imported": [],
        "skipped": [],
        "duplicates_only": [],
        "errors": [],
    }

    def log_delivery(level: int, msg: str, **fields: Any) -> None:
        log_event(logger, "corpus.livraisons.import", level=level, msg=msg, **fields)

    try:
        state = _load_state(state_path)
    except LivraisonError as exc:
        error = str(exc)
        summary["ok"] = False
        summary["errors"].append({"folder": "", "error": error})
        log_delivery(
            logging.ERROR, "etat livraisons illisible",
            **_make_log_fields(status="error", folder="", error=error),
        )
        return summary

    if pull:
        try:
            pull_result = pull_fn(repo_dir) or {}
        except Exception as exc:
            pull_result = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        if not isinstance(pull_result, dict):
            pull_result = {"ok": bool(pull_result)}
        if not pull_result.get("ok"):
            error = str(pull_result.get("error") or "git pull impossible")
            summary["ok"] = False
            summary["errors"].append({"folder": "", "error": f"git pull: {error}"})
            log_delivery(
                logging.ERROR, "git pull livraisons impossible",
                **_make_log_fields(status="error", folder="", error=f"git pull: {error}"),
            )
            return summary
        summary["pulled"] = True

    root = repo_dir / "livraisons"
    if not root.is_dir():
        summary["processed"] = []
        return summary
    folders = sorted(
        path
        for path in root.iterdir()
        if path.is_dir() and DATE_DIR_RE.match(path.name)
    )
    dedup_index = collect_dedup.GlobalDedupIndex(dedup_db_path)
    try:
        dedup_index.sync_from_corpus(corpus_index_path, corpus_dir=corpus_dir)
    except Exception as exc:
        error = f"index anti-doublon indisponible: {exc}"
        summary["ok"] = False
        summary["errors"].append({"folder": "", "error": error})
        log_delivery(
            logging.ERROR, "index anti-doublon livraisons indisponible",
            **_make_log_fields(status="error", folder="", error=error),
        )
        return summary

    for folder in folders:
        folder_name = folder.name
        if folder_name in state["imported"]:
            summary["skipped"].append(folder_name)
            continue
        collection = f"livraison-{folder_name[2:]}"
        temp_root = Path(tempfile.mkdtemp(prefix=f"livraison-{folder_name}-"))
        staging_dir = temp_root / "staging"
        staging_dir.mkdir(parents=True, exist_ok=True)
        try:
            prepared = _prepare_delivery(
                folder,
                collection=collection,
                staging_dir=staging_dir,
                dedup_index=dedup_index,
            )
            kept = prepared["kept"]
            duplicates = prepared["duplicates"]
            archives = prepared["archives"]
            manifest = prepared.get("manifest")
            delivery_format = str(prepared.get("format") or "tar")
            manifest_articles = int((manifest or {}).get("articles") or 0)
            if dry_run:
                entry = {
                    "folder": folder_name,
                    "collection": collection,
                    "format": delivery_format,
                    "added": len(kept),
                    "duplicates": len(duplicates),
                    "status": "dry_run",
                }
                summary["processed"].append(entry)
                log_delivery(
                    logging.INFO, "livraison Muse verifiee (dry-run)",
                    **_make_log_fields(
                        status="dry_run", folder=folder_name,
                        collection=collection, added=len(kept),
                        duplicates=len(duplicates), archives=len(archives),
                        delivery_format=delivery_format,
                        manifest_articles=manifest_articles,
                    ),
                )
                continue
            if not kept:
                fr_labels = None
                imported_at = _now_iso(now)
                state["imported"][folder_name] = {
                    "collection": collection,
                    "format": delivery_format,
                    "archives": archives,
                    "manifest": manifest,
                    "added": 0,
                    "duplicates": len(duplicates),
                    "imported_at": imported_at,
                    "fr_labels": fr_labels,
                }
                _save_state(state_path, state)
                summary["processed"].append({
                    "folder": folder_name,
                    "collection": collection,
                    "format": delivery_format,
                    "added": 0,
                    "duplicates": len(duplicates),
                    "status": "duplicates_only",
                })
                summary["duplicates_only"].append(folder_name)
                log_delivery(
                    logging.INFO, "livraison Muse deja presente (doublons uniquement)",
                    **_make_log_fields(
                        status="duplicates_only", folder=folder_name,
                        collection=collection, added=0,
                        duplicates=len(duplicates), archives=len(archives),
                        delivery_format=delivery_format,
                        manifest_articles=manifest_articles,
                    ),
                )
                continue

            for rel, text, _fingerprint in kept:
                target = staging_dir / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(text, encoding="utf-8")

            import_fn = importer
            if import_fn is None:
                def import_fn(stage: Path, name: str) -> dict[str, Any]:
                    return _default_importer(
                        stage, name, corpus_dir=corpus_dir,
                        repo_dir=corpus_repo, container=container,
                    )
            import_result = import_fn(staging_dir, collection) or {}
            if not isinstance(import_result, dict) or not import_result.get("ok"):
                detail = (
                    import_result.get("error")
                    if isinstance(import_result, dict)
                    else "resultat invalide"
                )
                raise LivraisonError(
                    f"import de collection echoue: {detail or 'import-collect a echoue'}"
                )

            fr_labels: dict[str, Any] | None = None
            if label_fn is not None:
                try:
                    fr_labels = _trim_fr_labels(label_fn(collection))
                except Exception as exc:
                    fr_labels = {
                        "ok": False,
                        "error": f"{type(exc).__name__}: {exc}",
                    }
            imported_at = _now_iso(now)
            state["imported"][folder_name] = {
                "collection": collection,
                "format": delivery_format,
                "archives": archives,
                "manifest": manifest,
                "added": len(kept),
                "duplicates": len(duplicates),
                "imported_at": imported_at,
                "fr_labels": fr_labels,
            }
            _save_state(state_path, state)
            for rel, _text, fingerprint in kept:
                dedup_index.remember(f"{collection}/{rel}", collection, fingerprint)
            summary["processed"].append({
                "folder": folder_name,
                "collection": collection,
                "format": delivery_format,
                "added": len(kept),
                "duplicates": len(duplicates),
                "status": "imported",
            })
            summary["imported"].append(folder_name)
            level = logging.INFO if (fr_labels or {}).get("ok", True) else logging.WARNING
            log_delivery(
                level, "livraison Muse importee",
                **_make_log_fields(
                    status="imported", folder=folder_name,
                    collection=collection, added=len(kept),
                    duplicates=len(duplicates), archives=len(archives),
                    delivery_format=delivery_format,
                    manifest_articles=manifest_articles,
                    fr_labels=fr_labels,
                ),
            )
        except Exception as exc:
            error = str(exc) if isinstance(exc, LivraisonError) else f"{type(exc).__name__}: {exc}"
            summary["ok"] = False
            summary["errors"].append({"folder": folder_name, "error": error})
            log_delivery(
                logging.ERROR, "livraison Muse en erreur",
                **_make_log_fields(
                    status="error", folder=folder_name,
                    collection=collection, error=error,
                ),
            )
        finally:
            shutil.rmtree(temp_root, ignore_errors=True)
    return summary


def run_livraisons(
    *,
    repo_dir: Path | None = None,
    state_path: Path | None = None,
    data_dir: Path | None = None,
    corpus_dir: Path | None = None,
    corpus_repo: Path | None = None,
    dedup_db_path: Path | None = None,
    corpus_index_path: Path | None = None,
    container: str = "websearch-agent",
    puller: Callable[[Path], dict[str, Any]] | None = None,
    importer: Callable[[Path, str], dict[str, Any]] | None = None,
    labeler: Callable[[str], dict[str, Any]] | None = None,
    now: datetime | None = None,
    dry_run: bool = False,
    pull: bool = True,
    write_lock_path: Path | None = None,
) -> dict[str, Any]:
    """Importe les livraisons sous verrou partage ; passe son tour si occupe."""
    paths = collector.default_paths()
    data_dir = Path(data_dir or paths["data_dir"])
    state_path = Path(
        state_path or os.getenv("LIVRAISONS_STATE_PATH")
        or (data_dir / "livraisons-state.json")
    )
    lock_path = (
        Path(write_lock_path)
        if write_lock_path is not None
        else write_lock.default_path(state_path.parent)
    )
    summary: dict[str, Any] = {
        "ok": True,
        "pulled": False,
        "processed": [],
        "imported": [],
        "skipped": [],
        "duplicates_only": [],
        "errors": [],
    }
    lock = None if dry_run else write_lock.CorpusWriteLock(lock_path)
    if lock is not None:
        try:
            acquired = lock.acquire(timeout=0.0)
        except write_lock.WriteLockError as exc:
            message = f"verrou d'ecriture corpus indisponible ({lock_path}): {exc}"
            logger.error(message)
            summary["ok"] = False
            summary["errors"].append({"folder": "", "error": message})
            log_event(
                logger,
                "corpus.livraisons.import",
                level=logging.ERROR,
                msg=message,
                **_make_log_fields(status="error", folder="", error=message),
            )
            return summary
        if not acquired:
            message = f"livraison Muse ignoree: verrou d'ecriture corpus occupe ({lock_path})"
            logger.info(message)
            summary["skipped_reason"] = "write_lock_busy"
            log_event(
                logger,
                "corpus.livraisons.import",
                level=logging.INFO,
                msg=message,
                **_make_log_fields(
                    status="skipped_write_lock",
                    folder="",
                    reason="write_lock_busy",
                ),
            )
            return summary
    try:
        result = _run_livraisons_unlocked(
            repo_dir=repo_dir,
            state_path=state_path,
            data_dir=data_dir,
            corpus_dir=corpus_dir,
            corpus_repo=corpus_repo,
            dedup_db_path=dedup_db_path,
            corpus_index_path=corpus_index_path,
            container=container,
            puller=puller,
            importer=importer,
            labeler=labeler,
            now=now,
            dry_run=dry_run,
            pull=pull,
        )
        if not dry_run and isinstance(result, dict):
            target_repo = (
                Path(corpus_repo) if corpus_repo is not None
                else paths["repo"]
            )
            result["push"] = collector.push_corpus_repo(target_repo)
        return result
    finally:
        if lock is not None:
            lock.release()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Importe les livraisons Muse depuis nws-livraisons."
    )
    parser.add_argument("--repo", type=Path, default=None,
                        help="depot nws-livraisons (defaut: ../nws-livraisons)")
    parser.add_argument("--state", type=Path, default=None,
                        help="etat JSON (defaut: data/livraisons-state.json)")
    parser.add_argument("--data-dir", type=Path, default=None)
    parser.add_argument("--corpus-dir", type=Path, default=None)
    parser.add_argument("--corpus-repo", type=Path, default=None)
    parser.add_argument("--dedup-db", type=Path, default=None)
    parser.add_argument("--corpus-index", type=Path, default=None)
    parser.add_argument("--container", default="websearch-agent")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-pull", action="store_true")
    return parser


def _load_env() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        print("python-dotenv absent : variables d'environnement non chargees", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    configure_logging()
    paths = collector.default_paths()
    data_dir = args.data_dir or paths["data_dir"]
    summary = run_livraisons(
        repo_dir=args.repo,
        state_path=args.state or (Path(data_dir) / "livraisons-state.json"),
        data_dir=data_dir,
        corpus_dir=args.corpus_dir or paths["corpus"],
        corpus_repo=args.corpus_repo or paths["repo"],
        dedup_db_path=args.dedup_db or paths["dedup_db"],
        corpus_index_path=args.corpus_index or paths["corpus_index"],
        container=args.container,
        dry_run=args.dry_run,
        pull=not args.no_pull,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary.get("ok") else 1


if __name__ == "__main__":
    _load_env()
    raise SystemExit(main())
