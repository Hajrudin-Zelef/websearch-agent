# sources/corpus_store.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Store de l'overlay du corpus — ecritures sandboxees, tombstones, git.
**Emplacement** : `sources/corpus_store.py`

## API publique

- `class CorpusPathError` — Chemin refuse : sortie du sandbox ou emplacement interne.
- `def resolve_chunk_path(rel: str)` — Chemin d'ecriture (overlay) valide pour `rel`. Leve CorpusPathError.
- `def base_path(rel: str)`
- `def add_deletion(rel: str, reason: str='')`
- `def remove_deletion(rel: str)`
- `def read_effective(rel: str)` — Contenu effectif et couche ('base'|'add'|'override'), ou (None, None).
- `def list_history(rel: str | None=None, limit: int=50)` — Entrees d'historique, de la plus recente a la plus ancienne.
- `def restore_history(entry_id: str)` — Rejoue l'etat d'avant une mutation. Une entree de restauration est ajoutee.
- `def write_chunk(rel: str, text: str, *, message: str | None=None)` — Ecrit un chunk dans l'overlay (ajout ou surcharge).
- `def delete_chunk(rel: str, *, reason: str='')` — Supprime un chunk. Base -> tombstone reversible ; overlay -> fichier.
- `def restore_chunk(rel: str)` — Annule un tombstone, ou retire une surcharge (retour a la base).
- `def ensure_git()` — Initialise le depot git de l'overlay si absent. Best-effort.

## Dépendances

- `core.logging_setup`
- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.
- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- `corpus.mutation.delete`
- `corpus.mutation.restore`
- `corpus.mutation.write`
- `exception.suppressed`

## Tests associés

- `tests/test_corpus_dedup.py`
- `tests/test_corpus_export.py`
- `tests/test_corpus_store.py`
- `tests/test_logging_instrumentation.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
