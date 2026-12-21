# routes/admin.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Routes admin — panneau d'administration.
**Emplacement** : `routes/admin.py`

## API publique

- `async def login_info()`
- `async def login(req: auth_mod.LoginRequest, request: Request)`
- `async def logout(request: Request)`
- `async def check_auth(request: Request)` — Verifie si l'admin est authentifie.
- `async def setup_2fa(request: Request)` — Retourne les informations de setup 2FA (pas de secret exposed).
- `async def admin_ui()` — Sert le panneau d'administration.
- `async def reveal_env_key(key: str, request: Request)` — Revele la vraie valeur d'une variable d'env (admin auth uniquement).
- `async def get_env()`
- `async def set_env(request: Request)`
- `async def get_sources()`
- `async def get_pools()`
- `async def test_source(tool: str, request: Request)`
- `async def toggle_source(name: str, request: Request)`
- `async def get_models()` — Modele de chat courant, budgets reels et catalogue disponible.
- `async def update_models(request: Request)` — Enregistre le modele de chat et les budgets (valides et bornes).
- `async def get_router()`
- `def get_logs_v2(limit: int=Query(300, ge=1, le=1000), level: str=Query(''), category: str=Query(''), q: str=Query(''), minutes: int=Query(0, ge=0, le=43200), noise: bool=Query(False), event_prefix: str=Query(''), ts_from: str=Query(''), ts_to: str=Query(''))`
- `async def get_logs(lines: int=Query(200, ge=1, le=1000))`
- `async def get_clients()`
- `async def set_client_enrich(client_id: str, request: Request)`
- `async def create_new_client(request: Request)`
- `async def get_client_detail(client_id: str)`
- `async def set_client_plan(client_id: str, request: Request)`
- `async def deactivate(client_id: str)`
- `async def activate(client_id: str)`
- `async def remove_client(client_id: str)`
- `async def regenerate(client_id: str)`
- `async def get_client_logs(client_id: str, limit: int=Query(100, ge=1, le=1000))`
- `async def get_metrics_history(since_seconds: int=Query(3600, ge=60, le=604800))`
- `async def get_single_client_stats(client_id: str)`
- `async def update_scopes(client_id: str, request: Request)` — Met à jour les scopes d'un client.
- `async def list_scopes()` — Retourne la liste des scopes disponibles.
- `async def update_rate_limit(client_id: str, request: Request)` — Met à jour le rate limit d'un client (requests par minute).
- `async def service_status()` — Etat du service systemd.
- `async def service_restart(request: Request)` — Redemarre le service via systemctl (en background).
- `async def service_stop(request: Request)` — Arrete le service via systemctl (en background).
- `async def clear_cache()` — Vide le cache LRU.
- `async def get_settings()`
- `async def update_settings(request: Request)`
- `async def get_account()`
- `async def update_account_email(request: Request)`
- `async def update_account_password(request: Request)`
- `async def get_sessions(request: Request)`
- `async def disconnect_session(token_prefix: str)`
- `async def get_security()`
- `async def toggle_2fa(request: Request)`
- `async def get_plugins()`
- `async def toggle_plugin(name: str, request: Request)`
- `async def get_developer()`
- `async def update_developer(request: Request)`
- `async def update_api_keys(request: Request)`
- `async def export_data(format: str=Query('json', pattern='^(json|csv)$'))`
- `async def delete_history()`
- `async def disconnect_all(request: Request)`
- `async def reset_settings()` — Remet les preferences a zero sans detruire les secrets du compte.
- `async def docs_ui()` — Sert la documentation interactive.
- `async def docs_file(filename: str)` — Sert un document Markdown de docs-users/ pour la page Documentation.
- `async def diagnostic(request: Request)` — Version, schéma, espace disque et dernière sauvegarde (session admin).
- `async def system_health(request: Request)` — CPU/RAM/disque/température, dépendances et saturation (session admin).
- `async def serve_admin_static(filename: str)` — Sert les fichiers statiques du dossier admin (CSS, JS, images, etc.).

## Dépendances

- `clients`
- `core`
- `core.cache`
- `core.logging_setup`
- `core.models`
- `core.monitoring`
- `core.password`
- `core.secrets`
- `core.settings`
- `core.source_health`
- `core.ssrf`
- `core.system_health`
- `core.version`
- `routes.auth`
- `routes.guards`
- `routes.rate_limit`
- `sources`
- `sources.groups`
- `sources.registry`
- `sources.router`
- `threads`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.
- Traite des requetes HTTP.

## Événements loggés

- `admin.action`
- `auth.login.failure`
- `auth.login.success`
- `auth.logout`
- `auth.ratelimit`
- `exception.suppressed`

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_admin_ia.py`
- `tests/test_admin_keys.py`
- `tests/test_admin_mobile_cards.py`
- `tests/test_admin_sources.py`
- `tests/test_alerts_ui.py`
- `tests/test_auth_security.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_backup_restore.py`
- `tests/test_client_plans.py`
- `tests/test_collect_fetch.py`
- `tests/test_cookie_secure.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_mobile.py`
- `tests/test_corpus_render.py`
- `tests/test_corpus_ui.py`
- `tests/test_csrf.py`
- `tests/test_dashboard_ui.py`
- `tests/test_deepsearch.py`
- `tests/test_diagnostic.py`
- `tests/test_docs.py`
- `tests/test_docs_users.py`
- `tests/test_feedback.py`
- `tests/test_feedback_api.py`
- `tests/test_feedback_contract.py`
- `tests/test_feedback_ui.py`
- `tests/test_fr_labeling.py`
- `tests/test_import_livraisons.py`
- `tests/test_integration.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_metrics_ui.py`
- `tests/test_oauth.py`
- `tests/test_observability_ui.py`
- `tests/test_public_docs.py`
- `tests/test_rag_contract.py`
- `tests/test_rag_routes.py`
- `tests/test_release_hygiene.py`
- `tests/test_routes.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`
- `tests/test_settings_contract.py`
- `tests/test_settings_modal.py`
- `tests/test_sources_health_api.py`
- `tests/test_ssrf.py`
- `tests/test_system_health.py`
- `tests/test_systemctl.py`
- `tests/test_totp_persistence.py`

## Points de vigilance

- 9 bloc(s) `except Exception` (chacun est journalise).
