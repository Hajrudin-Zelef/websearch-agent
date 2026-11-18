# scripts/check_sources.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Verification fonctionnelle des sources de recherche.
**Emplacement** : `scripts/check_sources.py`

## API publique

- `def build_plan()`
- `def run_check(tool: str, query: str, timeout: float=20.0)`
- `def summarize(results: list[dict], min_ok: int)`
- `def main(argv: list[str] | None=None)`

## Dépendances

- `sources`
- `sources._base`
- `sources.registry`
- `sources.router`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_sources_health_api.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
