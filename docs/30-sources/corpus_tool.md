# sources/corpus_tool.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Outil d'agent : recherche dans le corpus documentaire local (RAG).
**Emplacement** : `sources/corpus_tool.py`

## API publique

- `def corpus_search(query: str, max_results: int=5)` — Recherche dans le corpus local et retourne des fiches citees.

## Dépendances

- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_tool.py`

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
