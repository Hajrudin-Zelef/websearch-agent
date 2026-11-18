# sources/content_extractor.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Extraction de contenu — fetch URLs → texte lisible pour citations.
**Emplacement** : `sources/content_extractor.py`

## API publique

- `async def extract_content_async(urls: list[str])` — Extrait le contenu lisible d'une liste d'URLs (100% async).
- `def extract_content_from_results(urls: list[str])` — Version sync pour backward compatibility.
- `async def close_session()` — Ferme la session aiohttp (a appeler a l'arret du serveur).

## Dépendances

- `core.ssrf`

## Données et effets de bord

- Aucun effet de bord persistant identifie par l'analyse statique.

## Événements loggés

- `exception.suppressed`

## Tests associés

- Aucun test dedie.

## Points de vigilance

- 3 bloc(s) `except Exception` (chacun est journalise).
