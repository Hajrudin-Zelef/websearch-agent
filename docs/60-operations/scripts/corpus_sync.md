# scripts/corpus_sync.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Tire le corpus depuis son depot git puis reindexe (fail-open).
**Emplacement** : `scripts/corpus_sync.py`

## API publique

- `def main()`

## Dépendances

- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_sync.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
