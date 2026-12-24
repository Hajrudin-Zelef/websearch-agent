# core/search_enrich.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Mode d'enrichissement corpus de `/search`, reglable par client.
**Emplacement** : `core/search_enrich.py`

## API publique

- `def mode_for(client: dict | None)` — Mode effectif d'un client (off si inconnu ou valeur invalide).
- `def set_mode(client_id: str, mode: str)` — Enregistre le mode d'un client. Leve ValueError si le mode est inconnu.

## Dépendances

- `core.settings`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_rag_contract.py`
- `tests/test_search_enrich.py`
- `tests/test_search_relevance.py`

## Points de vigilance

- Aucun point de vigilance automatique.
