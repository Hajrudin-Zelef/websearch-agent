# core/circuit_breaker.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Circuit Breaker pour les sources externes.
**Emplacement** : `core/circuit_breaker.py`

## API publique

- `class CircuitBreaker` — Circuit breaker par source.

## Dépendances

- `core.logging_setup`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- `circuit.close`
- `circuit.half_open`
- `circuit.open`
- `circuit.open_empty`

## Tests associés

- `tests/test_router.py`
- `tests/test_source_telemetry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
