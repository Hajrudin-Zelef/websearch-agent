"""Formatage des chunks collectes : frontmatter enrichi, validation, dedup.

Fonctions pures (aucun acces reseau ni disque) partagees par les collecteurs
URL et flux RSS. Le format produit reste compatible avec `sources.corpus`.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import parse_qsl, urlencode, urlsplit


MIN_BODY_CHARS = 200
NEAR_DUP_THRESHOLD = 0.85
_TRACKING_KEYS = {"fbclid", "gclid", "igshid", "mc_cid", "mc_eid", "ref"}
_FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_STOPWORDS = frozenset({
    "les", "des", "une", "dans", "pour", "avec", "sur", "par", "pas", "que",
    "qui", "est", "sont", "aux", "ses", "leur", "leurs", "mais", "ou", "et",
    "the", "and", "for", "with", "from", "that", "this", "are", "was", "were",
    "have", "has", "into", "not", "you", "your", "its", "our", "their", "ont",
    "plus", "sans", "comme", "tout", "tous", "toute", "toutes", "entre", "apres",
    "avant", "selon", "chez", "etre", "avoir", "fait", "faire", "peut", "aussi",
    "can", "may", "will", "use", "used", "using", "one", "two", "all", "any",
    "more", "than", "when", "where", "which", "what", "how", "also", "been",
    "being", "because", "about", "over", "only", "then", "there", "these",
    "those", "such", "some", "other", "into",
})


class _TextExtractor(HTMLParser):
    _BLOCKS = {"p", "br", "div", "li", "h1", "h2", "h3", "h4", "tr"}

    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self._BLOCKS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._BLOCKS:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def html_to_text(raw: str) -> str:
    """Convertit du HTML (flux RSS) en texte lisible, paragraphes conserves."""
    text = html.unescape(raw or "")
    parser = _TextExtractor()
    try:
        parser.feed(text)
        parser.close()
        text = "".join(parser.parts)
    except Exception:  # silent-ok: HTML malforme, on garde le texte brut
        text = html.unescape(raw or "")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    paragraphs = [line for line in lines if line]
    return "\n\n".join(paragraphs).strip()


def _normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFD", (text or "").lower())
    return "".join(ch for ch in text if unicodedata.category(ch) != "Mn")


def slugify(text: str, max_len: int = 80) -> str:
    """Slug ASCII stable (minuscules, tirets), jamais vide."""
    normalized = _normalize_text(text)
    slug = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")
    slug = re.sub(r"-{2,}", "-", slug)
    if len(slug) > max_len:
        slug = slug[:max_len].rstrip("-")
    return slug or "chunk"


def canonical_url(url: str) -> str:
    """Cle canonique d'URL : sans schema/www/port defaut/fragment/tracking."""
    raw = (url or "").strip()
    if not raw:
        raise ValueError("URL vide")
    parts = urlsplit(raw)
    if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
        raise ValueError("URL invalide ou schema non autorise")
    host = parts.hostname.lower()
    if host.startswith("www."):
        host = host[4:]
    port = parts.port
    if port and not (
        (parts.scheme.lower() == "http" and port == 80)
        or (parts.scheme.lower() == "https" and port == 443)
    ):
        host = f"{host}:{port}"
    path = parts.path.rstrip("/")
    query_items = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        and key.lower() not in _TRACKING_KEYS
    ]
    query = urlencode(query_items)
    return f"{host}{path}" + (f"?{query}" if query else "")


def content_hash(text: str) -> str:
    """SHA-256 du contenu normalise (espaces collapses)."""
    normalized = re.sub(r"\s+", " ", text or "").strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def derive_keywords(title: str, content: str, limit: int = 8) -> list[str]:
    """Mots-cles simples (frequence, accents retires), toujours au moins un."""
    scores: dict[str, int] = {}
    first_seen: dict[str, int] = {}
    position = 0

    def add(text: str, bonus: int) -> None:
        nonlocal position
        cleaned = re.sub(r"https?://\S+", " ", text or "")
        for token in re.findall(r"[a-z0-9]+", _normalize_text(cleaned)):
            if len(token) < 3 or token.isdigit() or token in _STOPWORDS:
                continue
            scores[token] = scores.get(token, 0) + 1 + bonus
            first_seen.setdefault(token, position)
            position += 1

    add(title or "", 3)
    add(content or "", 0)
    if not scores:
        return ["actualite"]
    ordered = sorted(scores.items(), key=lambda item: (-item[1], first_seen[item[0]]))
    return [word for word, _score in ordered[: max(1, limit)]]


def _yaml(value: str) -> str:
    return json.dumps(str(value), ensure_ascii=False)


def _iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_chunk_markdown(
    *,
    collection: str,
    title: str,
    content: str,
    source_url: str,
    channel: str,
    fetched_at: str | None = None,
    domain: str = "",
    section: str = "",
    keywords: list[str] | None = None,
) -> str:
    """Genere un chunk Markdown complet (frontmatter + corps) au format corpus."""
    clean_title = re.sub(r"\s+", " ", (title or "")).strip() or "Sans titre"
    clean_content = (content or "").strip()
    clean_domain = slugify(domain or section or "general")
    clean_section = (section or domain or "Collecte").strip() or "Collecte"
    clean_collection = slugify(collection)
    words = [slugify(word) for word in (keywords or [])]
    words = [word for word in words if word and word != "chunk"][:10]
    if not words:
        words = derive_keywords(clean_title, clean_content)
    stamp = fetched_at or _iso_now()
    digest = content_hash(clean_content)
    chunk_id = f"{clean_collection}/{clean_domain}/{slugify(clean_title)}"
    line_count = max(1, len(clean_content.splitlines()))
    front = [
        "---",
        f'id: {_yaml(chunk_id)}',
        f'title: {_yaml(clean_title)}',
        f'domain: {_yaml(clean_domain)}',
        'role: "reference"',
        'task: "reference"',
        "actors: []",
        "dates: []",
        f'keywords: [{", ".join(_yaml(word) for word in words)}]',
        f'source: {_yaml(source_url)}',
        f'source_anchor: {_yaml(clean_title)}',
        f"source_lines: [1, {line_count}]",
        f'section: {_yaml(clean_section)}',
        f'fetched_at: {_yaml(stamp)}',
        f'content_hash: {_yaml(digest)}',
        f'fetch_channel: {_yaml(channel)}',
        'status: "ok"',
        "---",
        "",
    ]
    body = f"# {clean_title}\n\n{clean_content}\n"
    return "\n".join(front) + "\n" + body


def validate_chunk_markdown(text: str) -> tuple[bool, str]:
    """Valide un chunk avant import. Retourne (ok, raison)."""
    match = _FM_RE.match(text or "")
    if not match:
        return False, "frontmatter absent"
    front = match.group(1)
    body = text[match.end():].strip()
    title_match = re.search(r"^title:\s*(.+)$", front, re.MULTILINE)
    title = title_match.group(1).strip().strip('"') if title_match else ""
    if not title:
        return False, "titre absent"
    keywords_match = re.search(r"^keywords:\s*(.+)$", front, re.MULTILINE)
    keywords = keywords_match.group(1).strip() if keywords_match else ""
    if not keywords or keywords in ("[]", '""'):
        return False, "mots-cles absents"
    status_match = re.search(r"^status:\s*(.+)$", front, re.MULTILINE)
    status = status_match.group(1).strip().strip('"') if status_match else ""
    if status != "ok":
        return False, "status non ok"
    if len(body) < MIN_BODY_CHARS:
        return False, f"corps trop court (< {MIN_BODY_CHARS} caracteres)"
    return True, ""


def _near_tokens(title: str, content: str) -> set[str]:
    head = (content or "")[:400]
    tokens = re.findall(r"[a-z0-9]+", _normalize_text(f"{title or ''} {head}"))
    return {token for token in tokens if len(token) > 2}


def is_near_duplicate(
    left_title: str,
    left_content: str,
    right_title: str,
    right_content: str,
    threshold: float = NEAR_DUP_THRESHOLD,
) -> bool:
    """Quasi-doublon : Jaccard des tokens titre + 400 premiers caracteres."""
    left = _near_tokens(left_title, left_content)
    right = _near_tokens(right_title, right_content)
    if not left or not right:
        return False
    return (len(left & right) / len(left | right)) >= threshold
