"""Index global anti-doublon pour les nouveaux chunks collectes.

L'ancien corpus est considere comme fige : il n'est jamais modifie. Seules ses
empreintes sont lues (index corpus en lecture seule, ou scan de fichiers en
repli) dans une base separee `data/collect_dedup.sqlite`. Les nouveaux chunks
identiques a l'existant ou a d'autres nouveaux sont ignores avant import.
"""

from __future__ import annotations

import hashlib
import logging
import re
import sqlite3
from pathlib import Path

from sources import corpus

logger = logging.getLogger("websearch-agent.collect.dedup")

_SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks_fp (
    path TEXT PRIMARY KEY,
    corpus TEXT NOT NULL,
    fingerprint TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_fp_fp ON chunks_fp(fingerprint);
"""


def content_fingerprint(body: str) -> str:
    """Empreinte exacte d'un corps de chunk (titre d'en-tete et espaces ignores)."""
    lines = (body or "").strip().splitlines()
    if lines and re.match(r"^#{1,6}\s+", lines[0].strip()):
        lines = lines[1:]
    normalized = re.sub(r"\s+", " ", "\n".join(lines)).strip().casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


class GlobalDedupIndex:
    """Base SQLite separee des empreintes de chunks (lecture seule sur l'ancien)."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    def _connect(self) -> sqlite3.Connection:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.executescript(_SQLITE_SCHEMA)
        return conn

    def _meta(self, conn: sqlite3.Connection, key: str) -> str:
        row = conn.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return str(row[0]) if row else ""

    def _set_meta(self, conn: sqlite3.Connection, key: str, value: str) -> None:
        conn.execute(
            "INSERT INTO meta(key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, value),
        )

    def count(self) -> int:
        if not self.db_path.is_file():
            return 0
        conn = self._connect()
        try:
            return int(conn.execute("SELECT COUNT(*) FROM chunks_fp").fetchone()[0])
        finally:
            conn.close()

    def lookup(self, fingerprint: str, limit: int = 3) -> list[dict]:
        if not fingerprint or not self.db_path.is_file():
            return []
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT path, corpus FROM chunks_fp WHERE fingerprint=? "
                "ORDER BY path LIMIT ?",
                (fingerprint, max(1, int(limit))),
            ).fetchall()
            return [{"path": str(path), "corpus": str(corpus_name)} for path, corpus_name in rows]
        finally:
            conn.close()

    def remember(self, path: str, corpus_name: str, fingerprint: str) -> None:
        if not path or not fingerprint:
            return
        conn = self._connect()
        try:
            conn.execute(
                "INSERT INTO chunks_fp(path, corpus, fingerprint) VALUES (?,?,?) "
                "ON CONFLICT(path) DO UPDATE SET corpus=excluded.corpus, "
                "fingerprint=excluded.fingerprint",
                (str(path), str(corpus_name), str(fingerprint)),
            )
            conn.commit()
        finally:
            conn.close()

    def _replace_rows(self, records: list[tuple[str, str, str]], source: str) -> dict:
        conn = self._connect()
        try:
            conn.execute("DELETE FROM chunks_fp")
            conn.executemany(
                "INSERT OR REPLACE INTO chunks_fp(path, corpus, fingerprint) VALUES (?,?,?)",
                records,
            )
            self._set_meta(conn, "source", source)
            conn.commit()
            total = int(conn.execute("SELECT COUNT(*) FROM chunks_fp").fetchone()[0])
        finally:
            conn.close()
        return {"synced": len(records), "skipped": False, "source": source, "total": total}

    def sync_from_corpus(
        self,
        corpus_index_path: Path | None,
        *,
        corpus_dir: Path | None = None,
    ) -> dict:
        """Synchronise les empreintes depuis l'index corpus (lecture seule) ou les fichiers."""
        index_path = Path(corpus_index_path) if corpus_index_path is not None else None
        signature = ""
        if index_path is not None and index_path.is_file():
            stat = index_path.stat()
            signature = f"{stat.st_mtime_ns}:{stat.st_size}"
            conn = self._connect()
            try:
                existing_sig = self._meta(conn, "corpus_index_sig")
                current_count = int(conn.execute("SELECT COUNT(*) FROM chunks_fp").fetchone()[0])
            finally:
                conn.close()
            if signature and existing_sig == signature and current_count > 0:
                return {
                    "synced": 0,
                    "skipped": True,
                    "source": "corpus_index",
                    "total": current_count,
                }
            try:
                src = sqlite3.connect(f"file:{index_path}?mode=ro", uri=True)
                try:
                    rows = src.execute("SELECT path, corpus, body FROM chunks").fetchall()
                finally:
                    src.close()
            except (sqlite3.Error, OSError) as exc:
                logger.warning("index corpus illisible pour l'anti-doublon (%s): %s", index_path, exc)
                rows = None
            if rows is not None:
                records = [
                    (str(path), str(corpus_name or ""), content_fingerprint(body or ""))
                    for path, corpus_name, body in rows
                    if path
                ]
                result = self._replace_rows(records, "corpus_index")
                conn = self._connect()
                try:
                    self._set_meta(conn, "corpus_index_sig", signature)
                    conn.commit()
                finally:
                    conn.close()
                return result

        if corpus_dir is not None and Path(corpus_dir).is_dir():
            records = self._scan_directory(Path(corpus_dir))
            return self._replace_rows(records, "files")

        return {"synced": 0, "skipped": True, "source": "none", "total": self.count()}

    def _scan_directory(self, corpus_dir: Path) -> list[tuple[str, str, str]]:
        records: list[tuple[str, str, str]] = []
        for path in sorted(corpus_dir.rglob("*.md")):
            if path.name in ("INDEX.md", "NOTES.md"):
                continue
            if any(part in (".git", ".vectors") for part in path.parts):
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                logger.warning("chunk illisible pendant l'anti-doublon (%s): %s", path, exc)
                continue
            parsed = corpus.parse_chunk(text)
            body = parsed.get("body") or text
            rel = str(path.relative_to(corpus_dir)).replace("\\", "/")
            corpus_name = rel.split("/", 1)[0] if "/" in rel else "corpus"
            records.append((rel, corpus_name, content_fingerprint(body)))
        return records
