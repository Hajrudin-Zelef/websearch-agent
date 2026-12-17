"""Outil d'agent : recherche dans le corpus documentaire local (RAG).

Retourne des resultats au format commun des outils (title/url/snippet) pour
que l'agent `/chat` puisse citer les fiches du corpus, comme `/search` et
`/deepsearch` le font deja.
"""

from __future__ import annotations

import logging

from sources import corpus

logger = logging.getLogger("websearch-agent.corpus.tool")


def corpus_search(query: str, max_results: int = 5) -> list[dict]:
    """Recherche dans le corpus local et retourne des fiches citees.

    Fail-open : liste vide si le corpus ne couvre pas ou si l'index est absent.
    """
    clean_query = (query or "").strip()
    if not clean_query:
        return []
    try:
        limit = max(1, min(int(max_results or 5), 10))
    except (TypeError, ValueError):  # silent-ok: borne par defaut
        limit = 5
    try:
        result = corpus.search(clean_query, limit)
    except Exception as exc:
        logger.warning("recherche corpus (chat) indisponible: %s", exc)
        return []
    if not isinstance(result, dict) or not result.get("covered"):
        return []
    hits = [hit for hit in (result.get("hits") or []) if isinstance(hit, dict)]
    if not hits:
        return []
    paths = [str(hit.get("path")) for hit in hits if hit.get("path")]
    try:
        sources = corpus.sources_for_paths(paths)
    except Exception as exc:
        logger.debug("sources_for_paths indisponible (chat): %s", exc)
        sources = {}
    rows: list[dict] = []
    for hit in hits[:limit]:
        path = str(hit.get("path") or "")
        source_url = str(sources.get(path, "") or "") if path else ""
        if not source_url.lower().startswith(("http://", "https://")):
            source_url = ""
        rows.append({
            "title": str(hit.get("title") or path or "Corpus"),
            "url": source_url,
            "snippet": str(hit.get("snippet") or ""),
            "content": "",
            "source": "corpus",
            "corpus": str(hit.get("corpus") or ""),
            "path": path,
        })
    return rows
