# scripts/corpus_repo_export.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Exporte le corpus vers un depot versionne.
**Emplacement** : `scripts/corpus_repo_export.py`

## API publique

- `def main()`

## Dépendances

- `sources`

## Données et effets de bord

- Lit/ecrit l'index corpus et/ou la couche overlay.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- Aucun test dedie.

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
