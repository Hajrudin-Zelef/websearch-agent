# scripts/gen_api_docs.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Exporte l'OpenAPI et un catalogue d'endpoints dans `docs/80-api/`.
**Emplacement** : `scripts/gen_api_docs.py`

## API publique

- `def build_openapi(schema: dict)`
- `def build_endpoints(schema: dict)`
- `def main()`

## Dépendances

- `server`

## Données et effets de bord

- Lit ou ecrit des fichiers sur disque.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_docs_coverage.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
