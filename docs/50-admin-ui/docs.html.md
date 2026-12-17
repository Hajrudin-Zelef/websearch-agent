# admin/docs.html

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fichier d'interface admin.
**Emplacement** : `admin/docs.html`

## API publique

- `closeSidebar()`
- `docFromHash()`
- `escapeHtml()`
- `filterDocs()`
- `groupBySection()`
- `loadDoc()`
- `renderNav()`
- `scrollTop()`
- `setActive()`
- `setBreadcrumb()`
- `toggleDocSidebar()`

## Dépendances

- Voir les imports/scripts de la page (`admin/index.html`).

## Données et effets de bord

- Element DOM `#doc-breadcrumb`
- Element DOM `#doc-content`
- Element DOM `#doc-nav`
- Element DOM `#doc-scroll`
- Element DOM `#doc-search`
- Element DOM `#doc-sidebar`

## Événements loggés

- Les actions passent par l'API admin journalisee.

## Tests associés

- `tests/test_collect_format.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_dedup.py`
- `tests/test_corpus_overlay.py`
- `tests/test_corpus_store.py`
- `tests/test_corpus_verify.py`
- `tests/test_diagnostic.py`
- `tests/test_docs.py`
- `tests/test_docs_coverage.py`
- `tests/test_docs_guard.py`
- `tests/test_docs_quality.py`
- `tests/test_docs_users.py`
- `tests/test_logging_instrumentation.py`
- `tests/test_public_docs.py`

## Points de vigilance

- Aucun point de vigilance automatique.
