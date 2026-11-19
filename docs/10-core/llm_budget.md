# core/llm_budget.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Budget mensuel du LLM : alerte a 80 %, arret a 100 %.
**Emplacement** : `core/llm_budget.py`

## API publique

- `def cap()`
- `def snapshot()`
- `def can_spend()`
- `def record(cost_usd: float)`

## Dépendances

- `core.settings`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_deepsearch.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
