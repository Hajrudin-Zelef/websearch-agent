# sources/news_rss.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Source Actualites - 112 flux RSS organises par categorie.
**Emplacement** : `sources/news_rss.py`

## API publique

- `def news_search(query: str='', max_results: int=5, max_results_per_feed: int=1, time_range: str | None=None)` — Recupere les articles RSS et filtre par query (parallelise + cache).
- `def invalidate_cache()` — Invalide tout le cache (utile pour les tests).

## Dépendances

- `sources.clean`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_corpus_push.py`
- `tests/test_feed_collector.py`
- `tests/test_search_relevance.py`
- `tests/test_write_lock.py`

## Points de vigilance

- Contient des `print()` (verifier qu'ils sont dans `__main__`).
