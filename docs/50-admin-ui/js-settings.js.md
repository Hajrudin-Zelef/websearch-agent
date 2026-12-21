# admin/js/settings.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/settings.js`

## API publique

- `addRefusalTag()`
- `anonymizeExistingIps()`
- `applyAppearance()`
- `applyTheme()`
- `changePassword()`
- `copyToClipboard()`
- `createApp()`
- `deleteHistory()`
- `disconnectAll()`
- `disconnectSession()`
- `exportData()`
- `loadAccount()`
- `loadApiClientsList()`
- `loadDeveloper()`
- `loadPlugins()`
- `loadSecurity()`
- `loadSessions()`
- `loadSettings()`
- `normalizeFontSize()`
- `removeRefusalTag()`
- `renderRefusalTags()`
- `renderSettingsMenu()`
- `resetSettings()`
- `saveDeveloper()`
- `saveSettings()`
- `settingsBackToMenu()`
- `settingsSelect()`
- `showApiKeyCard()`
- `toggle2FA()`
- `toggleClient()`
- `togglePlugin()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#apikey-display`
- Element DOM `#clientsecret-display`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_activity.py`
- `tests/test_activity_alerts.py`
- `tests/test_admin_keys.py`
- `tests/test_admin_sources.py`
- `tests/test_auto_fr_labels.py`
- `tests/test_backup_restore.py`
- `tests/test_doctor.py`
- `tests/test_fr_labeling.py`
- `tests/test_import_livraisons.py`
- `tests/test_integration.py`
- `tests/test_observability_ui.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_contract.py`
- `tests/test_run_fr_labels.py`
- `tests/test_search_enrich.py`
- `tests/test_secrets.py`
- `tests/test_secrets_resilience.py`
- `tests/test_settings.py`
- `tests/test_settings_contract.py`
- `tests/test_settings_modal.py`
- `tests/test_settings_resilience.py`
- `tests/test_source_groups.py`

## Points de vigilance

- Aucun point de vigilance automatique.
