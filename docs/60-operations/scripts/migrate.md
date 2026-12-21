# scripts/migrate.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Applique les migrations en attente.
**Emplacement** : `scripts/migrate.py`

## API publique

- `def main()`

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_apikeys.py`
- `tests/test_auth_security.py`
- `tests/test_client_plans.py`
- `tests/test_corpus.py`
- `tests/test_fr_labels_index.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
