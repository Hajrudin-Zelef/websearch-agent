# sources/just_scrape.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Just Scrape — recherche web via ScrapeGraph AI.
**Emplacement** : `sources/just_scrape.py`

## API publique

- `def just_scrape_search(query: str, max_results: int=5, time_range: str | None=None)` — Recherche web via ScrapeGraph AI.
- `def just_scrape_scrape(url: str)` — Extrait le contenu d'une page web.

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
