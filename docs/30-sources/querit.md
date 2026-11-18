# sources/querit.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Querit — recherche web via l'API Querit (querit.ai).
**Emplacement** : `sources/querit.py`

## API publique

- `def querit_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via Querit et retourne des resultats structures.

## Dépendances

- Aucune dependance interne.

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- Aucun test dedie.

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
