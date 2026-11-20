# scripts/fix_frontmatter_local.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Ajoute/complète le frontmatter des chunks. Tourne DANS le conteneur.
**Emplacement** : `scripts/fix_frontmatter_local.py`

## API publique

- `def build(rel, content)`

## Dépendances

- `sources`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 2 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
