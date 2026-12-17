# sources/wikipedia.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Wikipedia — recherche via l'API officielle (fr.wikipedia.org).
**Emplacement** : `sources/wikipedia.py`

## API publique

- `def wikipedia_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche Wikipedia et retourne une liste de résultats.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_collect_fetch.py`
- `tests/test_corpus_tool.py`
- `tests/test_groups.py`
- `tests/test_router.py`
- `tests/test_settings_contract.py`
- `tests/test_source_groups.py`
- `tests/test_sources_adapters.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
