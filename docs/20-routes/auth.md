# routes/auth.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Authentification admin — sessions, 2FA, middleware.
**Emplacement** : `routes/auth.py`

## API publique

- `class LoginRequest`
- `def generate_csrf_token(session_token: str)` — Jeton CSRF stable, lie a la session.
- `def validate_csrf_token(session_token: str, csrf_token: str)` — Verifie le jeton CSRF d'une session (comparaison a temps constant).
- `def require_admin_session(request)` — Exige une session admin valide. Retourne le token ou None.

## Dépendances

- `core.password`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_admin_keys.py`
- `tests/test_apikeys.py`
- `tests/test_auth.py`
- `tests/test_auth_security.py`
- `tests/test_collect_fetch.py`
- `tests/test_corpus_admin.py`
- `tests/test_csrf.py`
- `tests/test_docs.py`
- `tests/test_integration.py`
- `tests/test_jina_reader.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_logging_redaction.py`
- `tests/test_oauth.py`
- `tests/test_provider_breaker.py`
- `tests/test_rag_auth.py`
- `tests/test_rag_contract.py`
- `tests/test_routes.py`
- `tests/test_settings_contract.py`
- `tests/test_sources_health_api.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
