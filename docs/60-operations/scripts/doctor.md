# scripts/doctor.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Diagnostic de l'installation. Usage : scripts/doctor.py [--json] [--root DIR]
**Emplacement** : `scripts/doctor.py`

## API publique

- `def main()`

## Dépendances

- `core`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_doctor.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
