"""
Nettoyage commun des resultats de recherche (search, agent, deepsearch).

Idempotent : nettoyer deux fois donne le meme resultat. Ne supprime jamais une
ligne sauf doublon de texte (drop_duplicates).
"""

from __future__ import annotations

import html
import re
import unicodedata
from urllib.parse import urlsplit

_NOISE = re.compile(
    r"(skip to (main )?content|accept (all )?cookies|cookie (policy|settings)|subscribe to our newsletter|"
    r"sign up for|all rights reserved|aller au contenu|accepter les cookies|politique de confidentialit)",
    re.I,
)


def norm_url(url: str) -> str:
    try:
        u = urlsplit(url or "")
    except ValueError:  # silent-ok: URL invalide, on renvoie la valeur brute
        return url or ""
    host = (u.netloc or "").lower().removeprefix("www.")
    query = "&".join(
        q for q in (u.query or "").split("&")
        if q and not q.lower().startswith(("utm_", "fbclid", "gclid", "ref="))
    )
    return f"{host}{(u.path or '').rstrip('/')}" + (f"?{query}" if query else "")


def clean_text(text: str, limit: int = 500, strip_urls: bool = False) -> str:
    """Nettoie un texte court. `strip_urls` ne vaut que pour les extraits.

    Le contenu extrait (`content`) doit conserver ses URLs : elles portent
    l'information (ex. lecture d'une page) et servent aux citations.
    """
    text = text or ""
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    text = re.sub(r"^\s*Title:[^;]{0,300};\s*", "", text)
    text = re.sub(r"^\s*Site Name:\s*[^;]{0,80};\s*", "", text)
    text = re.sub(r"^\s*Site Name:\s*", "", text)
    text = re.sub(r"^\s*\d+\s+(second|minute|hour|day|week|month|year)s?\s+ago\s*[-–—:]\s*", "", text, flags=re.I)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    if strip_urls:
        text = re.sub(r"https?://\S+", " ", text)
    parts = [x for x in re.split(r"(?<=[.!?])\s+|\n+", text) if x and not _NOISE.search(x)]
    text = re.sub(r"\s+", " ", " ".join(parts)).strip()
    if len(text) > limit:
        cut = text[:limit]
        end = max(cut.rfind(". "), cut.rfind("! "), cut.rfind("? "))
        text = cut[: end + 1] if end > limit * 0.5 else cut.rsplit(" ", 1)[0] + "…"
    return text


_RELEVANCE_STOPWORDS = frozenset({
    "le", "la", "les", "un", "une", "des", "de", "du", "d", "l", "et", "ou",
    "a", "au", "aux", "en", "dans", "sur", "pour", "par", "avec", "sans",
    "ce", "cet", "cette", "ces", "qui", "que", "quoi", "dont", "est", "sont",
    "ete", "etre", "avoir", "il", "elle", "ils", "elles", "on", "nous",
    "vous", "je", "tu", "se", "sa", "son", "ses", "leur", "leurs", "mon",
    "ma", "mes", "ton", "ta", "tes", "notre", "nos", "votre", "vos", "plus",
    "moins", "tres", "bien", "tout", "tous", "toute", "toutes", "comme",
    "comment", "pourquoi", "quand", "quel", "quelle", "quels", "quelles",
    "the", "an", "and", "or", "of", "to", "in", "on", "for", "with", "is",
    "are", "was", "were", "be", "been", "it", "this", "that", "these",
    "those", "what", "which", "who", "how", "why", "when", "where", "from",
    "by", "at", "as", "about", "into", "than", "then", "also",
    "news", "latest", "recent", "recentes", "dernier", "derniers",
    "derniere", "dernieres", "nouveau", "nouveaux", "nouvelle", "nouvelles",
    "actualite", "actualites", "aujourd", "hui", "matin", "soir", "semaine",
    "jour", "jours", "mise", "mises", "veille",
})


def _relevance_tokens(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFD", str(text or "").lower())
    normalized = "".join(
        ch for ch in normalized if unicodedata.category(ch) != "Mn"
    )
    return re.findall(r"[a-z0-9]+", normalized)


def relevance_terms(query: str) -> list[str]:
    """Termes significatifs normalises (sans accents, stopwords/mots news)."""
    terms: list[str] = []
    for token in _relevance_tokens(query):
        if token in _RELEVANCE_STOPWORDS:
            continue
        if len(token) < 2 and not token.isdigit():
            continue
        if token not in terms:
            terms.append(token)
    return terms


def text_matches_terms(text: str, terms: list[str]) -> bool:
    if not terms:
        return True
    tokens = set(_relevance_tokens(text))
    return all(term in tokens for term in terms)


def filter_relevant_results(rows: list[dict], query: str) -> list[dict]:
    """Ne garde que les resultats contenant tous les termes significatifs."""
    terms = relevance_terms(query)
    if not terms:
        return list(rows or [])
    out: list[dict] = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        haystack = " ".join(
            str(row.get(key) or "") for key in ("title", "snippet", "content")
        )
        if text_matches_terms(haystack, terms):
            out.append(row)
    return out


def clean_results(
    rows: list[dict],
    snippet_limit: int = 500,
    content_limit: int = 3000,
    drop_duplicates: bool = True,
) -> list[dict]:
    """Nettoie title/snippet/content de chaque resultat (copie, l'entree n'est pas modifiee)."""
    out: list[dict] = []
    seen: set[str] = set()
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        item = dict(row)
        if item.get("title"):
            item["title"] = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", str(item["title"])))).strip()
        if item.get("snippet"):
            item["snippet"] = clean_text(str(item["snippet"]), snippet_limit, strip_urls=True)
        if item.get("content"):
            item["content"] = clean_text(str(item["content"]), content_limit)
        sig = re.sub(r"\W+", "", (item.get("snippet") or "").lower())[:80]
        if drop_duplicates and len(sig) >= 20 and sig in seen:
            continue
        if sig:
            seen.add(sig)
        out.append(item)
    return out


def clean_tool_result(result):
    """Nettoie le retour d'un outil de recherche si c'est une liste de resultats ; sinon inchange."""
    if isinstance(result, list) and result and all(isinstance(r, dict) for r in result):
        return clean_results(result)
    return result
