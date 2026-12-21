# scripts/run_fr_labels.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Pilote d'etiquetage FR (etape 4) : deepseek-v4.1-flash sur OpenCode Go.
**Emplacement** : `scripts/run_fr_labels.py`

## API publique

- `class CallResult`
- `class LabelCallError`
- `class OpenCodeGoClient` — Client synchrone OpenCode Go, retries et repli, transport injectable.
- `def run_pilot(*, db: Path, sample: int=200, concurrency: int=4, seed: int=DEFAULT_SEED, out_dir: Path, holdout_path: Path, report_path: Path, review_path: Path, dry_run: bool=False, exclude_holdout: bool=True, client: Any=None)`
- `def export_rejects(out_dir: Path, dest: Path, count: int, seed: int=DEFAULT_SEED)` — Exporte N rejets au hasard en markdown, sans aucun appel IA.
- `def main(argv: list[str] | None=None)`

## Dépendances

- `core.model_catalog`
- `core.secrets`
- `sources`

## Données et effets de bord

- Acces a une base SQLite locale.
- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_auto_fr_labels.py`
- `tests/test_import_livraisons.py`
- `tests/test_run_fr_labels.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
