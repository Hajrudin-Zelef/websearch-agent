# core/chunk_links.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Liens signes vers un chunk du corpus.
**Emplacement** : `core/chunk_links.py`

## API publique

- `def secret()` — Secret HMAC persistant (genere une fois si absent).
- `def base_url()` — Base publique des liens (env > settings > defaut).
- `def make_token(path: str)`
- `def verify_token(token: str)` — Retourne le chemin signe, ou None si le jeton est invalide.
- `def chunk_url(path: str)`

## Dépendances

- `core.settings`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_rag_contract.py`
- `tests/test_search_enrich.py`

## Points de vigilance

- Aucun point de vigilance automatique.
