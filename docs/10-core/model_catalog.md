# core/model_catalog.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Catalogue des modeles OpenCode (Zen + Go).
**Emplacement** : `core/model_catalog.py`

## API publique

- `def tier_for(input_price: float, output_price: float)`
- `def refresh(timeout: float=20.0)`
- `def load()`
- `def models(ensure_fresh: bool=True)`
- `def find(model_id: str, provider: str | None=None)`
- `def resolve(model_id: str | None)` — Modele + provider a utiliser (defaut: Go deepseek-v4.1-flash).
- `def estimate_cost(model, prompt_tokens, completion_tokens)` — Cout estime en USD (tokens x prix catalogue $/1M). None si modele inconnu.

## Dépendances

- `core.secrets`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_completion_budget.py`
- `tests/test_memory_tokens.py`
- `tests/test_model_catalog_fallback.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
