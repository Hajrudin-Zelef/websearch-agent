# sources/merge.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Fusion des resultats multi-sources.
**Emplacement** : `sources/merge.py`

## API publique

- `def canonical_url(url: str)` — URL canonique, stable entre sources (sans tracking ni fragment).
- `def rrf_merge(results_by_source: dict[str, list[dict]], k: int=60, weights: dict[str, float] | None=None, per_domain_cap: int=3, limit: int | None=None)` — Fusionne des listes classees (une par source) en un classement RRF.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus.py`
- `tests/test_crosslingual.py`
- `tests/test_merge.py`
- `tests/test_search_enrich.py`
- `tests/test_settings_contract.py`

## Points de vigilance

- Aucun point de vigilance automatique.
