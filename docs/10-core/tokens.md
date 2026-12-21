# core/tokens.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Comptage de tokens et fenetrage d'historique (tiktoken).
**Emplacement** : `core/tokens.py`

## API publique

- `def count(text: str)`
- `def count_message(message: dict)`
- `def count_messages(messages: list[dict])`
- `def fit_messages(messages: list[dict], max_tokens: int)` — Garde le message systeme puis les messages les plus recents dans le budget.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_collect_clean.py`
- `tests/test_completion_budget.py`
- `tests/test_corpus.py`
- `tests/test_corpus_overlay.py`
- `tests/test_csrf.py`
- `tests/test_deepsearch.py`
- `tests/test_empty_completion.py`
- `tests/test_fr_labels_index.py`
- `tests/test_memory_tokens.py`
- `tests/test_models.py`
- `tests/test_run_fr_labels.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
