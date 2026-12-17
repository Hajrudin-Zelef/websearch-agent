# routes/rate_limit.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Rate limiting — sliding window, borne, sans memory leak.
**Emplacement** : `routes/rate_limit.py`

## API publique

- `def get_client_ip(request)` — IP reelle du client : X-Real-IP (pose par nginx), sinon peer direct.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_apikeys.py`
- `tests/test_chat_stream.py`
- `tests/test_client_plans.py`
- `tests/test_collect_fetch.py`
- `tests/test_deepsearch.py`
- `tests/test_feedback_contract.py`
- `tests/test_integration.py`
- `tests/test_oauth.py`
- `tests/test_plans_concurrency.py`
- `tests/test_rate_limit.py`
- `tests/test_systemctl.py`
- `tests/test_upgrade.py`

## Points de vigilance

- Aucun point de vigilance automatique.
