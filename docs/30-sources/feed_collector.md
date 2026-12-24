# sources/feed_collector.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Collecte automatique de veille depuis une selection de flux RSS IA/tech.
**Emplacement** : `sources/feed_collector.py`

## API publique

- `def select_feeds(names: list[str] | None=None)` — Retourne les (cle, url) des flux demandes, en ignorant les cles inconnues.
- `def entry_published(entry: dict)` — Timestamp de publication d'une entree (published_parsed/updated_parsed).
- `def entry_content(entry: dict)` — Texte de l'entree : content le plus long, sinon summary/description.
- `def load_feed_entries(url: str)` — Charge un flux via feedparser ; retourne ses entrees (jamais None).
- `def collect_feeds(*, feed_state_path: Path, corpus_dir: Path, errors_path: Path, lock_path: Path, write_lock_path: Path | None=None, write_lock_timeout: float=1800.0, corpus_repo: Path | None=None, staging_root: Path | None=None, collection: str | None=None, feed_names: list[str] | None=None, days: int=7, max_per_feed: int=10, limit: int | None=None, dry_run: bool=False, ignore_window: bool=False, dedup_db_path: Path | None=None, corpus_index_path: Path | None=None, feed_loader=None, fetcher=None, importer=None, container: str='websearch-agent', push: bool=False, now: datetime | None=None)` — Collecte les nouveautes des flux retenus puis importe la collection.

## Dépendances

- `sources`
- `sources.collector`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_cli.py`
- `tests/test_corpus_push.py`
- `tests/test_feed_collector.py`
- `tests/test_write_lock.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
