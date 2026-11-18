# sources/corpus_sync.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Synchronisation du corpus depuis un depot git.
**Emplacement** : `sources/corpus_sync.py`

## API publique

- `def sync(repo: Path, corpus_dir: Path, *, apply: bool=False, reindex: Callable[..., Any] | None=None, timeout: int=120)` — Tire le depot puis (optionnellement) recopie vers la base et reindexe.

## Dépendances

- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_corpus_sync.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
