# sources/collector.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Collecteur d'URLs (inbox fichier -> staging valide -> corpus).
**Emplacement** : `sources/collector.py`

## API publique

- `class CollectError` — Erreur bloquante du collecteur.
- `class CollectorError` — Erreur d'etat ou de configuration du collecteur.
- `class AlreadyRunning` — Une collecte est deja en cours (verrou actif).
- `class FileLock` — Verrou de fichier simple (O_EXCL), avec reprise d'un verrou obsolete.
- `def extract_inbox_urls(text: str)` — Extrait les URLs (texte ou Markdown liste), lignes # ignorees, dedup canonical.
- `def remove_inbox_urls(text: str, done_urls: set[str])` — Retire du fichier les lignes dont toutes les URLs ont ete traitees.
- `def load_state(path: Path, *, key: str='urls')` — Charge l'etat JSON. Un etat corrompu leve CollectorError.
- `def save_state(path: Path, state: dict)`
- `def backoff_seconds(attempts: int)`
- `class CollectionStaging` — Staging d'une collection : dedup, formatage, validation, ecriture locale.
- `def default_paths()` — Chemins par defaut, surcharges par variables d'environnement.
- `def run_import_collect(staging_dir: Path, collection: str, *, corpus_dir: Path, repo_dir: Path, container: str='websearch-agent', push: bool=False, trigger_fr_labels: bool=True)` — Appelle `scripts/import-collect.sh` (copie, commit/tag, reindexation).
- `def push_corpus_repo(repo_dir: Path, *, timeout: float=120.0)` — Pousse les commits locaux de corpus vers origin/main, sans jamais forcer.
- `def collect_urls(*, inbox_path: Path, corpus_dir: Path, state_path: Path, errors_path: Path, lock_path: Path, write_lock_path: Path | None=None, write_lock_timeout: float=1800.0, corpus_repo: Path | None=None, staging_root: Path | None=None, collection: str | None=None, dry_run: bool=False, ignore_backoff: bool=False, ignore_window: bool=False, dedup_db_path: Path | None=None, corpus_index_path: Path | None=None, limit: int | None=None, fetcher=None, importer=None, container: str='websearch-agent', push: bool=False, now: datetime | None=None)` — Traite l'inbox d'URLs : fetch, formatage, staging, import, etat.

## Dépendances

- `core.logging_setup`
- `sources`
- `sources.collect_fetch`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `corpus.push`

## Tests associés

- `tests/test_collect_cli.py`
- `tests/test_collect_dedup.py`
- `tests/test_collector.py`
- `tests/test_corpus_push.py`
- `tests/test_feed_collector.py`
- `tests/test_import_livraisons.py`
- `tests/test_write_lock.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
