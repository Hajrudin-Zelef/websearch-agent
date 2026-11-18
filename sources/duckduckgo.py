"""
Source DuckDuckGo — recherche web via ddgs (sans API key).
Retourne [{"title", "url", "snippet"}].

Le backend par defaut est `html` : les backends `auto`/`duckduckgo`/`lite` sont
regulierement bloques (CAPTCHA, 202). Le backend est configurable via DDG_BACKEND
et la region via DDG_REGION.
"""

import logging
import os
import time

logger = logging.getLogger("websearch-agent.duckduckgo")

_client = None

_BACKEND_DEFAULT = "html"
_REGION_DEFAULT = "fr-fr"
_TIME_MAP = {"day": "d", "week": "w", "month": "m", "year": "y"}


def _get_client():
    global _client
    if _client is None:
        from ddgs import DDGS
        _client = DDGS()
    return _client


def _settings() -> tuple[str, str]:
    backend = (os.getenv("DDG_BACKEND") or _BACKEND_DEFAULT).strip() or _BACKEND_DEFAULT
    region = (os.getenv("DDG_REGION") or _REGION_DEFAULT).strip() or _REGION_DEFAULT
    return backend, region


def duckduckgo_search(query: str, max_results: int = 5, time_range: str | None = None) -> list[dict[str, str]]:
    """Recherche web via DuckDuckGo et retourne des resultats structures."""
    client = _get_client()
    backend, region = _settings()

    kwargs: dict = {"backend": backend, "region": region}
    if time_range in _TIME_MAP:
        kwargs["timelimit"] = _TIME_MAP[time_range]

    attempts = [backend] + [b for b in ("html", "lite") if b != backend]
    rows: list = []
    last_exc: Exception | None = None
    for attempt, current in enumerate(attempts):
        try:
            kwargs["backend"] = current
            rows = list(client.text(query, max_results=max_results, **kwargs))
            if rows:
                break
        except Exception as exc:
            last_exc = exc
            logger.warning(
                "DuckDuckGo backend %s en echec (%s)%s",
                current, type(exc).__name__,
                ", nouvel essai" if attempt + 1 < len(attempts) else "",
            )
            if attempt + 1 < len(attempts):
                time.sleep(0.4)
    if not rows and last_exc is not None:
        logger.warning("Erreur DuckDuckGo (tous backends): %s", last_exc)
        raise last_exc

    results: list[dict[str, str]] = []
    for r in rows:
        results.append({
            "title": r.get("title", ""),
            "url": r.get("href", ""),
            "snippet": r.get("body", "")[:300],
        })

    if not results:
        logger.info("DuckDuckGo: aucun resultat (backend=%s, region=%s)", backend, region)

    return results[:max_results]


if __name__ == "__main__":
    import json
    import sys

    query = sys.argv[1] if len(sys.argv) > 1 else "latest AI news"
    results = duckduckgo_search(query)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"\n-> {len(results)} resultat(s)")
