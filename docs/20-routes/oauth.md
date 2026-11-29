# routes/oauth.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : OAuth2 Token Endpoint — authentification client_credentials avec JWT + scopes.
**Emplacement** : `routes/oauth.py`

## API publique

- `def create_access_token(client_id: str, client_name: str='', scopes: list[str] | None=None)` — Crée un JWT access token pour un client avec ses scopes.
- `def verify_access_token(token: str)` — Décode et valide un JWT. Retourne le payload ou None si invalide.
- `def decode_expired_token(token: str)` — Décode un JWT même expiré (pour le refresh). Retourne le payload ou None.
- `def extract_and_verify_client(request: Request)` — Extrait et vérifie l'identité du client via JWT ou API key.
- `def get_client_scopes(client: dict)` — Retourne les scopes d'un client. DB = source de verite (ignore JWT scopes).
- `def require_scope(required_scope: str)` — Decorator pour vérifier qu'un client a un scope donné.
- `class TokenRequest`
- `class TokenResponse`
- `async def token(req: TokenRequest, request: Request)`
- `class RefreshRequest`
- `async def refresh_token(req: RefreshRequest, request: Request)`

## Dépendances

- `clients`
- `core.api_calls`
- `routes.rate_limit`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_oauth.py`
- `tests/test_rag_contract.py`

## Points de vigilance

- Aucun point de vigilance automatique.
