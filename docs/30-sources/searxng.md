# sources/searxng.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source SearXNG — recherche web via une instance SearXNG self-hosted ou publique.
**Emplacement** : `sources/searxng.py`

## API publique

- `def searxng_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via SearXNG et retourne des resultats structures.

## Dépendances

- `core.secrets`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_admin_sources.py`
- `tests/test_budget.py`
- `tests/test_doctor.py`
- `tests/test_groups.py`
- `tests/test_merge.py`
- `tests/test_search_read_top.py`
- `tests/test_source_groups.py`
- `tests/test_sources_adapters.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_registry.py`
- `tests/test_system_health.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
