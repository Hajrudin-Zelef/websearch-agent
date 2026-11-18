# admin/docs.html

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/docs.html`

## API publique

- `ChatBot()`
- `apiCall()`
- `fetchWithRetry()`
- `filterDocs()`
- `filterTS()`
- `getStyle()`
- `goTSPage()`
- `render()`
- `renderTS()`
- `safeSearch()`
- `showDoc()`
- `toggleDocSidebar()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#doc-breadcrumb`
- Element DOM `#doc-nav`
- Element DOM `#doc-search`
- Element DOM `#doc-sidebar`
- Element DOM `#faq-container`
- Element DOM `#faq-info`
- Element DOM `#faq-pagination`
- Element DOM `#faq-search`
- Element DOM `#page-auth`
- Element DOM `#page-changelog`
- Element DOM `#page-endpoints`
- Element DOM `#page-errors`
- Element DOM `#page-faq`
- Element DOM `#page-install`
- Element DOM `#page-intro`
- Element DOM `#page-quickstart`
- Element DOM `#page-ratelimit`
- Element DOM `#page-sdk-curl`
- Element DOM `#page-sdk-js`
- Element DOM `#page-sdk-python`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_overlay.py`
- `tests/test_corpus_store.py`
- `tests/test_corpus_verify.py`
- `tests/test_docs.py`
- `tests/test_docs_coverage.py`
- `tests/test_docs_quality.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_sources_adapters.py`

## Points de vigilance

- Aucun point de vigilance automatique.
