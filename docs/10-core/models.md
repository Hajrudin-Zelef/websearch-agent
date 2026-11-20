# core/models.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Modeles LLM — pool, selection aleatoire, clients OpenAI.
**Emplacement** : `core/models.py`

## API publique

- `def completion_budget(base: int, model_id: str | None)` — Budget de completion reel pour un modele donne.

## Dépendances

- `core.model_catalog`
- `core.settings`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_completion_budget.py`
- `tests/test_corpus_ui.py`
- `tests/test_memory_tokens.py`
- `tests/test_models.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
