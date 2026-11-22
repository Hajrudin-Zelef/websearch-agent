# admin/login.html

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/login.html`

## API publique

- `handleLogin()`
- `initLoginInfo()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#login-btn`
- Element DOM `#login-error`
- Element DOM `#login-form`
- Element DOM `#password`
- Element DOM `#totp-field`
- Element DOM `#totp_code`
- Element DOM `#username`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_auth_security.py`
- `tests/test_csrf.py`
- `tests/test_integration.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_routes.py`

## Points de vigilance

- Aucun point de vigilance automatique.
