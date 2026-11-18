# scripts/configure_mcporter.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Script de configuration mcporter avec les credentials depuis settings.json.
**Emplacement** : `scripts/configure_mcporter.py`

## API publique

- `def get_credential(key: str)` — Lit un credential depuis settings.json.
- `def configure_mcporter_server(name: str, env_vars: dict)` — Configure un serveur mcporter avec les variables d'environnement.
- `def main()`

## Dépendances

- `core.settings`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
- Contient des `print()` (verifier qu'ils sont dans `__main__`).
