# core/source_telemetry.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Telemetrie unifiee des appels de sources.
**Emplacement** : `core/source_telemetry.py`

## API publique

- `def record_call(source: str, results: Any, duration: float, origin: str='search', error: bool=False, exc: BaseException | None=None)` — Enregistre un appel de source et retourne son issue.

## Dépendances

- `core.circuit_breaker`
- `core.logging_setup`
- `core.monitoring`
- `core.source_health`
- `sources._base`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_source_telemetry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
