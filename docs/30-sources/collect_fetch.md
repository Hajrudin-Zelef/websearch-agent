# sources/collect_fetch.py

> Document généré par `scripts/gen_docs.py`. Ne pas éditer à la main.

**Rôle** : Recuperation d'une URL : natif d'abord (Wikipedia, documents bruts), Jina en repli.
**Emplacement** : `sources/collect_fetch.py`

## API publique

- `class FetchError` — Echec de recuperation d'une URL (reseau, contenu vide, SSRF).
- `class BlockedError` — Page bloquee (CAPTCHA, verification humaine, HTTP 401/403/451).
- `def detect_block_page(title: str, content: str)` — Detecte une page de defi CAPTCHA/blocage. Retourne une raison ou ''.
- `class RateLimiter` — Espacement minimal entre deux requetes (horloge/sleep injectables).
- `def default_limiter()` — Limiteur conservateur 20 RPM (sûr aussi en repli sans clé Jina).
- `def wiki_api_url(url: str)` — Retourne (langue, titre) pour une URL d'article Wikipedia, sinon None.
- `def fetch_wikipedia(url: str, *, get=None)` — Recupere le texte d'un article via l'API MediaWiki officielle.
- `def extract_jina_body(text: str)` — Retire le preambule Jina (Title/URL Source/...) et garde le Markdown.
- `def fetch_url(url: str, *, validate=None, wikipedia_fetcher=None, jina_fetcher=None, jina_reader_fn=None, http_get=None, limiter: RateLimiter | None=None, max_chars: int=60000)` — Recupere une URL : natif prioritaire, Jina uniquement en repli.

## Dépendances

- `core.ssrf`
- `sources`

## Données et effets de bord

- Traite des requetes HTTP.

## Événements loggés

- Aucun evenement dedie (erreurs via `exception.suppressed`).

## Tests associés

- `tests/test_collect_fetch.py`
- `tests/test_collector.py`
- `tests/test_feed_collector.py`

## Points de vigilance

- 4 bloc(s) `except Exception` (chacun est journalise).
