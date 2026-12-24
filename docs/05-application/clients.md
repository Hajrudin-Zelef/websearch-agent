# clients.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Clients API — gestion des clés d'API pour les apps connectées.
**Emplacement** : `clients.py`

## API publique

- `def create_client(name: str, description: str='', scopes: list[str] | None=None, rate_limit: int | None=None, plan: str='basic')` — Crée un nouveau client avec une clé d'API et un client_secret. Retourne le client avec les credentials.
- `def list_clients(include_inactive: bool=False)` — Liste tous les clients.
- `def get_client(client_id: str)` — Récupère un client par son ID.
- `def get_client_by_api_key(api_key: str)` — Récupère un client par sa clé d'API (via le hash).
- `def authenticate_client(client_id: str, client_secret: str)` — Authentifie un client via client_id + client_secret (pour OAuth2 token endpoint).
- `def deactivate_client(client_id: str)` — Désactive un client (révoque sa clé).
- `def activate_client(client_id: str)` — Réactive un client.
- `def delete_client(client_id: str)` — Supprime un client et ses logs.
- `def regenerate_api_key(client_id: str)` — Régénère la clé d'API et le client_secret d'un client. Retourne les nouveaux credentials.
- `def update_client_scopes(client_id: str, scopes: list[str])` — Met à jour les scopes d'un client. Retourne le client mis à jour.
- `def update_client_plan(client_id: str, plan: str)` — Change le plan d'un client et aligne son rate_limit sur celui du plan.
- `def update_client_rate_limit(client_id: str, rate_limit: int)` — Met à jour le rate limit d'un client (requests per 60s). Retourne le client mis à jour.
- `def log_request(client_id: str, endpoint: str, method: str, status_code: int, ip_address: str='', user_agent: str='', metadata: dict=None)` — Log une requête API effectuée par un client avec métadonnées.
- `def get_client_logs(client_id: str, limit: int=50)` — Récupère les logs récents d'un client.
- `def get_client_stats()` — Statistiques globales sur les clients.

## Dépendances

- `core.plans`

## Données et effets de bord

- Acces a une base SQLite locale.
- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_admin_mobile_cards.py`
- `tests/test_apikeys.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_client_plans.py`
- `tests/test_csrf.py`
- `tests/test_fr_labeling.py`
- `tests/test_integration.py`
- `tests/test_no_prints.py`
- `tests/test_oauth.py`
- `tests/test_plans_concurrency.py`
- `tests/test_rag_contract.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`
- `tests/test_search_relevance.py`
- `tests/test_upgrade.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
