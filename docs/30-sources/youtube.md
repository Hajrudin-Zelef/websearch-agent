# sources/youtube.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source YouTube — recherche video via yt-dlp.
**Emplacement** : `sources/youtube.py`

## API publique

- `def youtube_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche YouTube via yt-dlp et retourne des resultats structures.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_health_selection.py`
- `tests/test_router.py`
- `tests/test_source_telemetry.py`
- `tests/test_sources_health_api.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
