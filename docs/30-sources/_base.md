# sources/_base.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Contrat commun des adaptateurs de sources : classification d'erreur et
**Emplacement** : `sources/_base.py`

## API publique

- `def classify_error(exc: BaseException)` — Taxonomie stable : auth, quota, network, parse, unknown.
- `def validate_results(rows: object)` — Garde les lignes exploitables, deduplique par URL, preserve l'ordre.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus.py`
- `tests/test_corpus_admin.py`
- `tests/test_corpus_overlay.py`
- `tests/test_corpus_store.py`
- `tests/test_count_mojibake.py`
- `tests/test_propose_holdout_v4.py`
- `tests/test_public_docs.py`
- `tests/test_run_fr_labels.py`
- `tests/test_sources_adapters.py`
- `tests/test_sources_registry.py`

## Points de vigilance

- Aucun point de vigilance automatique.
