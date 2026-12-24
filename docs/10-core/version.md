# core/version.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Version de l'application : fichier `VERSION` + commit de build optionnel.
**Emplacement** : `core/version.py`

## API publique

- `def version()` — Version lisible (ex. 1.0.0), lue dans le fichier VERSION.
- `def commit()` — Commit de build (12 caractères), vide hors image Docker.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_auto_fr_labels.py`
- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_export.py`
- `tests/test_corpus_overlay.py`
- `tests/test_corpus_sync.py`
- `tests/test_corpus_ui.py`
- `tests/test_diagnostic.py`
- `tests/test_fr_labeling.py`
- `tests/test_fr_labels_index.py`
- `tests/test_licenses.py`
- `tests/test_migrations.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_rag_contract.py`
- `tests/test_routes.py`
- `tests/test_search_relevance.py`
- `tests/test_upgrade.py`
- `tests/test_version.py`

## Points de vigilance

- Aucun point de vigilance automatique.
