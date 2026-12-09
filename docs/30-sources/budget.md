# sources/budget.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Budget quotidien par source : evite d'epuiser un fournisseur payant.
**Emplacement** : `sources/budget.py`

## API publique

- `def remaining(tool: str)` — Quota restant, ou None si la source est illimitee.
- `def try_consume(tool: str)` — Reserve une unite de quota. False si le quota est epuise.
- `def exhausted(tool: str)`
- `def paid_used()` — Appels payants consommes aujourd'hui (somme des compteurs quotas).
- `def paid_cap()` — Plafond global d'appels payants / jour (0 = illimite).
- `def paid_cap_reached()`
- `def snapshot()`

## Dépendances

- `core.settings`
- `sources.registry`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_admin_ia.py`
- `tests/test_budget.py`
- `tests/test_completion_budget.py`
- `tests/test_crosslingual.py`
- `tests/test_deepsearch.py`
- `tests/test_empty_completion.py`
- `tests/test_memory_tokens.py`
- `tests/test_observability_ui.py`
- `tests/test_rag_contract.py`
- `tests/test_source_groups.py`
- `tests/test_sources_health_api.py`

## Points de vigilance

- Aucun point de vigilance automatique.
