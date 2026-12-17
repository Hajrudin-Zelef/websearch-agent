# sources/github.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source GitHub — recherche de repos via l'API officielle.
**Emplacement** : `sources/github.py`

## API publique

- `def github_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche GitHub et retourne une liste de repos.

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_fetch.py`
- `tests/test_logging_redaction.py`
- `tests/test_release_hygiene.py`
- `tests/test_router.py`
- `tests/test_source_telemetry.py`
- `tests/test_sources_health_api.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
