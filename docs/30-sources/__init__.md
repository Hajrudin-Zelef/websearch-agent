# sources/__init__.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Package sources — point d'entree unique pour toutes les sources de donnees.
**Emplacement** : `sources/__init__.py`

## API publique

- `def get_source(name: str)` — Retourne la fonction de recherche d'une source par son nom (lazy).
- `def list_sources()` — Retourne la liste des sources avec leurs metadonnees.
- `def search(source_name: str, query: str, **kwargs)` — Recherche unifiee — appelle la bonne source par son nom (lazy).
- `def smart_search(query: str, max_results: int=5)` — Recherche intelligente — route automatiquement vers les sources pertinentes.

## Dépendances

- `core.logging_setup`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `source.call.end`
- `source.call.error`

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 1 bloc(s) `except Exception` (chacun est journalise).
