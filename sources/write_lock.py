"""Verrou d'ecriture partage entre la collecte et l'import des livraisons.

Le verrou est un `flock` sur `data/corpus-write.lock` : le noyau le libere
automatiquement si le processus se termine ou plante. Le fichier reste en place
pour eviter toute course entre inodes lors des ouvertures concurrentes.
"""

from __future__ import annotations

import errno
import fcntl
import logging
import os
import stat
import time
from pathlib import Path

logger = logging.getLogger("websearch-agent.write_lock")

DEFAULT_LOCK_NAME = "corpus-write.lock"
LOCK_MODE = 0o666


class WriteLockError(RuntimeError):
    """Erreur d'acquisition ou de configuration du verrou d'ecriture."""


class WriteLockBusy(WriteLockError):
    """Le verrou est deja detenu par un autre processus."""


class WriteLockPermissionError(WriteLockError):
    """Le verrou ou son dossier n'est pas accessible avec les droits courants."""


def default_path(data_dir: Path) -> Path:
    """Chemin du verrou partage, surchargeable par CORPUS_WRITE_LOCK_PATH."""
    override = os.getenv("CORPUS_WRITE_LOCK_PATH")
    if override:
        return Path(override).expanduser()
    return Path(data_dir) / DEFAULT_LOCK_NAME


class CorpusWriteLock:
    """Verrou `flock` partage, avec attente optionnelle et erreurs distinctes."""

    def __init__(self, path: Path, *, poll_interval: float = 0.1) -> None:
        self.path = Path(path)
        self.poll_interval = max(0.01, float(poll_interval))
        self._fd: int | None = None
        self._held = False

    @property
    def held(self) -> bool:
        return self._held

    def _open_fd(self) -> int:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        except PermissionError as exc:
            raise WriteLockPermissionError(
                f"impossible de preparer le dossier du verrou {self.path}: "
                f"permissions ({exc})"
            ) from exc
        except OSError as exc:
            raise WriteLockError(
                f"impossible de preparer le dossier du verrou {self.path}: {exc}"
            ) from exc
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_RDWR, LOCK_MODE)
        except PermissionError as exc:
            raise WriteLockPermissionError(
                f"impossible d'ouvrir le verrou {self.path}: permissions ({exc})"
            ) from exc
        except OSError as exc:
            if exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS):
                raise WriteLockPermissionError(
                    f"impossible d'ouvrir le verrou {self.path}: permissions ({exc})"
                ) from exc
            raise WriteLockError(
                f"impossible d'ouvrir le verrou {self.path}: {exc}"
            ) from exc
        try:
            mode = stat.S_IMODE(os.fstat(fd).st_mode)
            if mode != LOCK_MODE:
                try:
                    os.fchmod(fd, LOCK_MODE)
                except PermissionError as exc:
                    raise WriteLockPermissionError(
                        f"impossible d'ajuster les permissions du verrou {self.path}: "
                        f"permissions ({exc})"
                    ) from exc
        except WriteLockError:
            os.close(fd)
            raise
        except OSError as exc:
            os.close(fd)
            if exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS):
                raise WriteLockPermissionError(
                    f"impossible d'ajuster les permissions du verrou {self.path}: "
                    f"permissions ({exc})"
                ) from exc
            raise WriteLockError(
                f"impossible d'ajuster les permissions du verrou {self.path}: {exc}"
            ) from exc
        return fd

    def try_acquire(self) -> bool:
        """Tente une acquisition immediate ; False seulement si le verrou est pris."""
        if self._held:
            return True
        fd = self._open_fd()
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:  # silent-ok: verrou detenu par un autre processus
            os.close(fd)
            return False
        except PermissionError as exc:
            os.close(fd)
            raise WriteLockPermissionError(
                f"impossible de verrouiller {self.path}: permissions ({exc})"
            ) from exc
        except OSError as exc:
            os.close(fd)
            if exc.errno in (errno.EACCES, errno.EPERM, errno.EROFS):
                raise WriteLockPermissionError(
                    f"impossible de verrouiller {self.path}: permissions ({exc})"
                ) from exc
            raise WriteLockError(
                f"impossible de verrouiller {self.path}: {exc}"
            ) from exc
        self._fd = fd
        self._held = True
        return True

    def acquire(self, timeout: float | None = 0.0) -> bool:
        """Acquiert le verrou ; retourne False apres timeout si occupe."""
        if self._held:
            return True
        if self.try_acquire():
            return True
        if timeout is None:
            deadline: float | None = None
        else:
            try:
                wait = float(timeout)
            except (TypeError, ValueError):
                raise WriteLockError(f"timeout de verrou invalide: {timeout!r}")
            if wait <= 0:
                return False
            deadline = time.monotonic() + wait
        while True:
            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                time.sleep(min(self.poll_interval, remaining))
            else:
                time.sleep(self.poll_interval)
            if self.try_acquire():
                return True

    def release(self) -> None:
        if not self._held and self._fd is None:
            return
        fd = self._fd
        self._fd = None
        self._held = False
        if fd is None:
            return
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        except OSError as exc:
            logger.debug("deverrouillage %s: %s", self.path, exc)
        finally:
            try:
                os.close(fd)
            except OSError as exc:
                logger.debug("fermeture du verrou %s: %s", self.path, exc)

    def __enter__(self) -> "CorpusWriteLock":
        if not self.acquire(timeout=0.0):
            raise WriteLockBusy(f"verrou d'ecriture deja occupe: {self.path}")
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.release()
