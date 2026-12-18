"""Recuperation d'une URL : natif d'abord (Wikipedia, documents bruts), Jina en repli.

Chaque appel passe d'abord par la garde SSRF. Le limiteur de debit est
partage par le collecteur : 20 req/min sans cle Jina, plus rapide avec cle.
"""

from __future__ import annotations

import logging
import re
import time
import unicodedata
from urllib.parse import unquote, urlsplit

import requests

from core.secrets import has_secret
from core.ssrf import validate_url_for_fetch
from sources import collect_clean, jina_reader

logger = logging.getLogger("websearch-agent.collect.fetch")

_NAMESPACES = {
    "special", "spécial", "fichier", "file", "image", "catégorie", "category",
    "discussion", "talk", "utilisateur", "user", "wikipédia", "wikipedia",
    "aide", "help", "portail", "portal", "modèle", "template", "mediawiki",
    "module", "sujet", "subject",
}
_DOCUMENT_SUFFIXES = (".md", ".txt", ".json", ".csv", ".yml", ".yaml")
_USER_AGENT = "NWS-Collector/1.0"


_TITLE_BLOCK_RE = re.compile(
    r"(just a moment|attention required|access denied|verify you are human|"
    r"checking your browser|security check|one more step|are you a robot|"
    r"human verification|ddos-guard|please wait)",
    re.IGNORECASE,
)
_BODY_BLOCK_RE = re.compile(
    r"(verify you are human|checking your browser before accessing|"
    r"please complete the security check|cf-chl|cf-turnstile|g-recaptcha|"
    r"h-captcha|captcha-delivery|unusual traffic from your computer|"
    r"enable javascript and cookies to continue|just a moment\.\.\.|"
    r"attention required!|access denied|are you a robot|"
    r"please verify you are human|prove you are human)",
    re.IGNORECASE,
)


class FetchError(RuntimeError):
    """Echec de recuperation d'une URL (reseau, contenu vide, SSRF)."""


class BlockedError(FetchError):
    """Page bloquee (CAPTCHA, verification humaine, HTTP 401/403/451)."""


def detect_block_page(title: str, content: str) -> str:
    """Detecte une page de defi CAPTCHA/blocage. Retourne une raison ou ''."""
    clean_title = re.sub(r"\s+", " ", title or "").strip()
    body = content or ""
    head = re.sub(r"\s+", " ", body[:1200])
    if clean_title:
        title_match = _TITLE_BLOCK_RE.search(clean_title)
        if title_match and (
            len(body) < 6000 or bool(_BODY_BLOCK_RE.search(head))
        ):
            return f"titre de blocage: {title_match.group(1).lower()}"
    if _BODY_BLOCK_RE.search(head) and len(body) < 5000:
        return "page de verification/captcha detectee"
    return ""


class RateLimiter:
    """Espacement minimal entre deux requetes (horloge/sleep injectables)."""

    def __init__(self, min_interval: float, *, clock=None, sleep=None) -> None:
        self.min_interval = max(0.0, float(min_interval))
        self._clock = clock or time.monotonic
        self._sleep = sleep or time.sleep
        self._last: float | None = None

    def wait(self) -> None:
        if self.min_interval <= 0:
            return
        now = self._clock()
        if self._last is not None:
            delay = self.min_interval - (now - self._last)
            if delay > 0:
                self._sleep(delay)
                now = self._clock()
        self._last = now


def default_limiter() -> RateLimiter:
    """20 RPM sans cle Jina, ~500 RPM avec cle."""
    return RateLimiter(0.15 if has_secret("JINA_API_KEY") else 3.0)


def wiki_api_url(url: str) -> tuple[str, str] | None:
    """Retourne (langue, titre) pour une URL d'article Wikipedia, sinon None."""
    try:
        parts = urlsplit(url or "")
    except ValueError:  # silent-ok: URL malformee, pas un article Wikipedia
        return None
    host = (parts.hostname or "").lower()
    if not host.endswith(".wikipedia.org") or host.count(".") < 2:
        return None
    if not parts.path.startswith("/wiki/"):
        return None
    title = unquote(parts.path[len("/wiki/"):]).replace("_", " ").strip()
    if not title:
        return None
    if ":" in title:
        prefix = title.split(":", 1)[0].strip().lower()
        if prefix in _NAMESPACES:
            return None
    return host.split(".", 1)[0], title


def fetch_wikipedia(url: str, *, get=None) -> dict | None:
    """Recupere le texte d'un article via l'API MediaWiki officielle."""
    parsed = wiki_api_url(url)
    if parsed is None:
        return None
    lang, title = parsed
    http_get = get or requests.get
    response = http_get(
        f"https://{lang}.wikipedia.org/w/api.php",
        params={
            "action": "query",
            "prop": "extracts",
            "explaintext": "1",
            "redirects": "1",
            "format": "json",
            "titles": title,
        },
        timeout=15,
        headers={"User-Agent": _USER_AGENT},
    )
    response.raise_for_status()
    data = response.json() or {}
    pages = (data.get("query") or {}).get("pages") or {}
    if not isinstance(pages, dict) or not pages:
        return None
    page = next(iter(pages.values()))
    if not isinstance(page, dict) or page.get("missing") is not None:
        return None
    content = str(page.get("extract") or "").strip()
    if not content:
        return None
    return {
        "url": url,
        "title": str(page.get("title") or title).strip(),
        "content": content,
        "channel": "native",
    }


def extract_jina_body(text: str) -> str:
    """Retire le preambule Jina (Title/URL Source/...) et garde le Markdown."""
    raw = text or ""
    marker = "Markdown Content:"
    if marker in raw:
        return raw.split(marker, 1)[1].strip()
    lines = raw.splitlines()
    while lines and re.match(
        r"^(Title|URL Source|Published Time|Warning|This is a cached snapshot)\b",
        lines[0].strip(),
        re.IGNORECASE,
    ):
        lines.pop(0)
    return "\n".join(lines).strip()


def _document_title(url: str) -> str:
    path = unquote(urlsplit(url or "").path or "")
    base = path.rsplit("/", 1)[-1].strip()
    if "." in base:
        base = base.rsplit(".", 1)[0]
    title = re.sub(r"[-_]+", " ", base).strip()
    return title or (urlsplit(url or "").hostname or "Document")


def _fetch_document(url: str, *, get=None) -> dict:
    http_get = get or requests.get
    response = http_get(url, timeout=15, headers={"User-Agent": _USER_AGENT})
    response.raise_for_status()
    content = str(response.text or "").strip()
    if not content:
        raise FetchError("document vide")
    return {
        "url": url,
        "title": _document_title(url),
        "content": content,
        "channel": "native",
    }


def _is_document_url(url: str) -> bool:
    path = (urlsplit(url or "").path or "").lower()
    return path.endswith(_DOCUMENT_SUFFIXES)


def _body_length_ok(title: str, content: str) -> bool:
    return len(f"# {title}\n\n{content}") >= 200


_TITLE_STOPWORDS = frozenset({
    "with", "from", "that", "this", "news", "dans", "pour", "plus", "sans",
    "les", "des", "une", "sur", "par", "est", "sont", "aux", "ses", "leur",
    "leurs", "mais", "the", "and", "for", "your", "have", "will", "what",
})


def _match_tokens(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFD", (text or "").lower())
    normalized = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return re.findall(r"[a-z0-9]+", normalized)


def _content_matches_title(title: str, content: str) -> bool:
    """Le contenu extrait doit mentionner au moins un terme significatif du titre."""
    title_tokens = [
        token for token in _match_tokens(title)
        if len(token) >= 4 and token not in _TITLE_STOPWORDS
    ]
    if not title_tokens:
        return True
    stripped = re.sub(r"\]\([^)]+\)", "] ", content or "")
    stripped = re.sub(r"https?://\S+", " ", stripped)
    content_tokens = set(_match_tokens(stripped))
    return any(token in content_tokens for token in title_tokens)


def _fetch_jina_clean(
    url: str,
    gate: RateLimiter,
    *,
    max_chars: int,
    reader,
) -> dict:
    """Chaine Jina propre : selector article -> main -> HTML+trafilatura -> defaut."""
    hostname = urlsplit(url).hostname
    attempts = (
        {"target_selector": "article"},
        {"target_selector": "main"},
        {"return_format": "html"},
        {},
    )
    last_reason = "contenu insuffisant"
    for opts in attempts:
        gate.wait()
        is_html = opts.get("return_format") == "html"
        read_max = 1_500_000 if is_html else max(60_000, max_chars)
        try:
            raw = reader(url, max_chars=read_max, timeout=30.0, **opts) or {}
        except Exception as exc:
            status_code = getattr(getattr(exc, "response", None), "status_code", None)
            if status_code == 422:
                last_reason = f"HTTP 422: {str(exc)[:160]}"
                logger.debug("Jina 422 (%s) pour %s, repli suivant", opts or "defaut", hostname)
                continue
            if status_code in (401, 403, 451):
                logger.warning("acces refuse (HTTP %s) pour %s", status_code, hostname)
                raise BlockedError(f"acces refuse (HTTP {status_code})") from exc
            logger.warning("recuperation Jina (%s) echouee pour %s: %s", opts or "defaut", hostname, exc)
            raise FetchError(f"recuperation impossible: {exc}") from exc
        title = str(raw.get("title") or "").strip() or _document_title(url)
        raw_content = str(raw.get("content") or "")
        if is_html:
            probe = extract_jina_body(raw_content) if "Markdown Content:" in raw_content else re.sub(r"<[^>]+>", " ", raw_content)
            reason = detect_block_page(title, probe)
            if reason:
                raise BlockedError(f"page bloquee: {reason}")
            content = collect_clean.extract_main_content(raw_content)
        else:
            body = extract_jina_body(raw_content)
            reason = detect_block_page(title, body)
            if reason:
                raise BlockedError(f"page bloquee: {reason}")
            content = collect_clean.clean_markdown_content(body)
        if not content or not _body_length_ok(title, content):
            last_reason = "contenu trop court"
            continue
        if not _content_matches_title(title, content):
            last_reason = "contenu hors sujet"
            continue
        if collect_clean.is_noisy_content(content):
            last_reason = "contenu encore bruite"
            continue
        return {
            "url": url,
            "title": title,
            "content": content[:max_chars],
            "channel": "jina",
        }
    raise FetchError(f"recuperation impossible: {last_reason}")


def fetch_url(
    url: str,
    *,
    validate=None,
    wikipedia_fetcher=None,
    jina_fetcher=None,
    jina_reader_fn=None,
    http_get=None,
    limiter: RateLimiter | None = None,
    max_chars: int = 60000,
) -> dict:
    """Recupere une URL : natif prioritaire, Jina uniquement en repli."""
    checker = validate or validate_url_for_fetch
    verdict = checker(url) or {}
    if not verdict.get("safe"):
        raise FetchError(f"URL refusee (SSRF): {verdict.get('reason', 'inconnue')}")

    gate = limiter or default_limiter()

    if wiki_api_url(url) is not None:
        gate.wait()
        try:
            native = (wikipedia_fetcher or fetch_wikipedia)(url)
            if native and str(native.get("content") or "").strip():
                return {
                    "url": url,
                    "title": str(native.get("title") or "").strip() or _document_title(url),
                    "content": str(native["content"]).strip()[:max_chars],
                    "channel": "native",
                }
        except Exception as exc:
            logger.debug("recuperation native Wikipedia echouee, repli Jina: %s", exc)

    if _is_document_url(url):
        gate.wait()
        try:
            native = _fetch_document(url, get=http_get)
            return {
                "url": url,
                "title": native["title"],
                "content": native["content"][:max_chars],
                "channel": "native",
            }
        except Exception as exc:
            logger.debug("recuperation native document echouee, repli Jina: %s", exc)

    if jina_fetcher is None:
        reader = jina_reader_fn or jina_reader.jina_read
        return _fetch_jina_clean(url, gate, max_chars=max_chars, reader=reader)

    gate.wait()
    try:
        raw = jina_fetcher(url) or {}
    except Exception as exc:
        status_code = getattr(getattr(exc, "response", None), "status_code", None)
        if status_code in (401, 403, 451):
            logger.warning("acces refuse (HTTP %s) pour %s", status_code, urlsplit(url).hostname)
            raise BlockedError(f"acces refuse (HTTP {status_code})") from exc
        logger.warning("recuperation Jina echouee pour %s: %s", urlsplit(url).hostname, exc)
        raise FetchError(f"recuperation impossible: {exc}") from exc
    content = collect_clean.clean_markdown_content(
        extract_jina_body(str(raw.get("content") or ""))
    )
    if not content:
        raise FetchError("contenu vide")
    title = str(raw.get("title") or "").strip() or _document_title(url)
    reason = detect_block_page(title, content)
    if reason:
        raise BlockedError(f"page bloquee: {reason}")
    return {
        "url": url,
        "title": title,
        "content": content[:max_chars],
        "channel": "jina",
    }
