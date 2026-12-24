# scripts/import_livraisons.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Import quotidien des livraisons Muse depuis `nws-livraisons`.
**Emplacement** : `scripts/import_livraisons.py`

## API publique

- `class LivraisonError` — Erreur bloquante pour un dossier de livraison (aucun import).
- `def verify_archive_sha256(archive: Path)` — Verifie une archive contre son fichier `.sha256` adjacent.
- `def safe_extract_tar(archive: Path, dest: Path)` — Extrait une archive sans lien, chemin absolu ni remontee.
- `def validate_delivery_chunk(text: str)` — Validation livraison : frontmatter, titre, mots-cles, corps indexable.
- `def run_livraisons(*, repo_dir: Path | None=None, state_path: Path | None=None, data_dir: Path | None=None, corpus_dir: Path | None=None, corpus_repo: Path | None=None, dedup_db_path: Path | None=None, corpus_index_path: Path | None=None, container: str='websearch-agent', puller: Callable[[Path], dict[str, Any]] | None=None, importer: Callable[[Path, str], dict[str, Any]] | None=None, labeler: Callable[[str], dict[str, Any]] | None=None, now: datetime | None=None, dry_run: bool=False, pull: bool=True, write_lock_path: Path | None=None)` — Importe les livraisons sous verrou partage ; passe son tour si occupe.
- `def build_parser()`
- `def main(argv: list[str] | None=None)`

## Dépendances

- `core.logging_setup`
- `sources`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `corpus.livraisons.import`

## Tests associés

- `tests/test_corpus_push.py`
- `tests/test_import_livraisons.py`
- `tests/test_livraisons_timer.py`
- `tests/test_write_lock.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
