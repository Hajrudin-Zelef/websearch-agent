"""Nettoyage du contenu collecte : retire navigation, pubs, pieds de page et images.

Utilise `trafilatura` (dependance existante) pour extraire l'article depuis du
HTML en repli, et un nettoyage Markdown conservateur dans tous les cas.
"""

from __future__ import annotations

import logging
import re

logger = logging.getLogger("websearch-agent.collect.clean")

_ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060\ufeff]")
_IMAGE_ONLY_RE = re.compile(r"^!\[[^\]]*\]\([^)]*\)\s*$")
_EMPTY_LINK_RE = re.compile(r"\[\]\([^)]*\)")
_LINK_ONLY_LINE_RE = re.compile(
    r"^(?:\s*(?:[*\-+]|\d+\.)?\s*)+(?:\[[^\]]*\]\([^)]*\)\s*)+$"
)
_NOISE_LINES = (
    re.compile(
        r"^(?:skip to (?:main )?content|aller au contenu|toggle .*menu|"
        r"toggle dark mode|toggle search form|search for:?|close menu|open menu)$",
        re.IGNORECASE,
    ),
    re.compile(r"^(?:advertisement|publicit[ée]|sponsored)\b.*$", re.IGNORECASE),
    re.compile(
        r"^(?:accept (?:all )?cookies|cookie (?:policy|settings|consent)|"
        r"politique de cookies|g[ée]rer les cookies|nous utilisons des cookies).*$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^(?:subscribe to our newsletter|sign up for|follow us|share (?:this|on)|"
        r"read more|related articles?|articles? li[ée]s?|[àa] lire aussi|"
        r"sur le m[êe]me sujet)$",
        re.IGNORECASE,
    ),
    re.compile(
        r"^(?:all rights reserved|tous droits r[ée]serv[ée]s|"
        r"you.?re reading|ftc:).*$",
        re.IGNORECASE,
    ),
)
_NOISE_HEADING_RE = re.compile(
    r"^#{1,6}\s*(?:featured|related|related articles|read more|more from .+|"
    r"[àa] lire aussi|sur le m[êe]me sujet|podcasts?)\s*$",
    re.IGNORECASE,
)
_NOISE_MARKERS = (
    "skip to main content",
    "toggle social",
    "toggle main menu",
    "toggle search form",
    "advertisement - scroll",
    "follow us",
    "cookie settings",
    "all rights reserved",
)


def clean_markdown_content(text: str) -> str:
    """Retire les blocs de bruit Markdown et normalise le texte restant."""
    source = _ZERO_WIDTH_RE.sub("", text or "")
    kept: list[str] = []
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped:
            kept.append("")
            continue
        stripped = _EMPTY_LINK_RE.sub("", stripped).strip()
        if not stripped:
            continue
        if any(pattern.match(stripped) for pattern in _NOISE_LINES):
            continue
        if _IMAGE_ONLY_RE.match(stripped) or _LINK_ONLY_LINE_RE.match(stripped):
            continue
        if _NOISE_HEADING_RE.match(stripped):
            break
        kept.append(line.rstrip())
    cleaned = "\n".join(kept)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def extract_main_content(html_text: str) -> str:
    """Extrait l'article principal depuis du HTML via trafilatura (markdown)."""
    raw = html_text or ""
    if "<" not in raw:
        return ""
    try:
        import trafilatura

        extracted = trafilatura.extract(
            raw,
            output_format="markdown",
            include_links=True,
            include_images=False,
        )
    except Exception as exc:
        logger.warning("extraction trafilatura impossible: %s", exc)
        return ""
    if not extracted:
        return ""
    return clean_markdown_content(extracted)


def is_noisy_content(text: str) -> bool:
    """Vrai si le contenu semble encore domine par menus/liens/publicites."""
    raw = text or ""
    low = raw.lower()
    markers = sum(1 for marker in _NOISE_MARKERS if marker in low)
    if markers >= 2:
        return True
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if not lines:
        return True
    link_lines = sum(
        1 for line in lines
        if _LINK_ONLY_LINE_RE.match(line) or _IMAGE_ONLY_RE.match(line)
    )
    return (link_lines / len(lines)) > 0.35
