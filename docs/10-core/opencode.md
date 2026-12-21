# core/opencode.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Client OpenCode (Zen / Go), compatible OpenAI.
**Emplacement** : `core/opencode.py`

## API publique

- `def session_id(client_id: str='', thread_id: str='')` — Identifiant de session stable (routage OpenCode + continuite).
- `def base_url(provider: str)`
- `def client_for(model_id: str, timeout: float=30.0, session: str | None=None)`
- `def reasoning_kwargs(model_id: str)` — Parametres de raisonnement selon la politique du catalogue.

## Dépendances

- `core.model_catalog`
- `core.secrets`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_auto_fr_labels.py`
- `tests/test_fr_labels_index.py`
- `tests/test_import_livraisons.py`
- `tests/test_memory_tokens.py`
- `tests/test_no_silent_errors.py`
- `tests/test_run_fr_labels.py`

## Points de vigilance

- Aucun point de vigilance automatique.
