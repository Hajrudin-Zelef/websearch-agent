# scripts/licenses.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Génère la liste des composants tiers (THIRD_PARTY.md).
**Emplacement** : `scripts/licenses.py`

## API publique

- `def collect()`
- `def render(rows: list[dict])`
- `def main()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_licenses.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
