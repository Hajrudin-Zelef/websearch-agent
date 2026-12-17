# admin/js/corpus/explorer.js

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/js/corpus/explorer.js`

## API publique

- `corpusCancelEdit()`
- `corpusClearEmptyFilter()`
- `corpusDeleteChunk()`
- `corpusEmptyFilterChip()`
- `corpusEnterEdit()`
- `corpusExplorerClearFilters()`
- `corpusExplorerLive()`
- `corpusExplorerLoad()`
- `corpusExplorerPage()`
- `corpusExplorerRecent()`
- `corpusExplorerReset()`
- `corpusKv()`
- `corpusLoadHistory()`
- `corpusLoadRecentPanel()`
- `corpusNewChunk()`
- `corpusOpenChunk()`
- `corpusRenderEmptyFilters()`
- `corpusRenderReader()`
- `corpusRestoreChunk()`
- `corpusRestoreHistory()`
- `corpusSaveChunk()`
- `corpusSyncRecentButton()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#cx-ed-meta`
- Element DOM `#cx-editor`
- Element DOM `#cx-history`
- Element DOM `#cx-preview`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_corpus_mobile.py`
- `tests/test_corpus_render.py`
- `tests/test_corpus_ui.py`

## Points de vigilance

- Aucun point de vigilance automatique.
