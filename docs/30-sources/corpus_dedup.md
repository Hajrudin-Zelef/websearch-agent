# sources/corpus_dedup.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Rapport de doublons du corpus — lecture seule.
**Emplacement** : `sources/corpus_dedup.py`

## API publique

- `class InvalidToken` — Le plan de doublons a change depuis le rapport (token perime).
- `def simhash(text: str)`
- `def jaccard(left: frozenset[int], right: frozenset[int])`
- `def hamming(a: int, b: int)`
- `def exact_plan()` — Plan de suppression des doublons exacts (garde un exemplaire par groupe).
- `def apply(token: str)` — Applique le plan exact. Tombstones uniquement, historique par fiche.
- `def report(near_threshold: int=3, limit: int=200)` — Rapport de doublons. Fail-open : jamais d'ecriture, jamais d'exception brute.

## Dépendances

- `core.logging_setup`
- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.

## Événements loggés

- `corpus.dedup.apply`
- `corpus.dedup.report`
- `exception.suppressed`

## Tests associés

- `tests/test_corpus_dedup.py`

## Points de vigilance

- 3 bloc(s) `except Exception` (chacun est journalise).
