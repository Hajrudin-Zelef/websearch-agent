# admin/js/apikeys.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/apikeys.js`

## API publique

- `addNewKey()`
- `buildAccordionGroup()`
- `buildProviderFields()`
- `buildProviderItem()`
- `copyApiKey()`
- `deletePoolKey()`
- `fallbackCopy()`
- `fetchRealKey()`
- `isKeyConfigured()`
- `isMaskedApiValue()`
- `loadAPIKeys()`
- `poolSlotState()`
- `renderAPIKeysForm()`
- `renderPools()`
- `setStatusBadgeText()`
- `toggleApiKeyEnabled()`
- `toggleKeyReveal()`
- `updateApiKeysStats()`
- `updateServiceStatus()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#apikeys-save-btn`
- Element DOM `#apikeys-save-text`
- Element DOM `#new-key-name`
- Element DOM `#new-key-value`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- Tests statiques UI (`tests/test_corpus_ui.py`).

## Points de vigilance

- Aucun point de vigilance automatique.
