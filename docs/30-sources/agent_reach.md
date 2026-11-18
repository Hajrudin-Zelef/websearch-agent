# sources/agent_reach.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Sources agent-reach — Web (Jina), GitHub (gh CLI), RSS (feedparser).
**Emplacement** : `sources/agent_reach.py`

## API publique

- `def agent_reach_web_search(query: str, max_results: int=5)` — Recherche web via Jina Reader (s.jina.ai).
- `def agent_reach_github_search(query: str, max_results: int=5)` — Recherche GitHub via gh CLI.
- `def agent_reach_rss_search(query: str, feed_url: str='https://hnrss.org/frontpage', max_results: int=5)` — Recherche dans un flux RSS via feedparser.

## Dépendances

- `core.secrets`
- `core.ssrf`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- `exception.suppressed`

## Tests associés

- `tests/test_health_selection.py`
- `tests/test_router.py`
- `tests/test_sources_registry.py`
- `tests/test_ssrf.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
