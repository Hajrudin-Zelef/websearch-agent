# admin/js/clients.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/clients.js`

## API publique

- `activateClient()`
- `buildClientLogsContent()`
- `changeClientEnrich()`
- `changeClientPlan()`
- `closeLogsPanel()`
- `copyClientKey()`
- `createClient()`
- `deactivateClient()`
- `deleteClient()`
- `loadClients()`
- `refreshLogsPanelIcons()`
- `regenerateClientKey()`
- `showClientLogs()`
- `showCreateClientModal()`
- `showCredentialsCard()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#logs-panel`
- Element DOM `#page-clients`

## Événements loggés

- Les actions passent par l'API admin journalisee.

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

- Aucun point de vigilance automatique.
