# sources/brightdata.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Brightdata — recherche web via Brightdata MCP (search_engine tool).
**Emplacement** : `sources/brightdata.py`

## API publique

- `def brightdata_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via Brightdata MCP search_engine tool.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
