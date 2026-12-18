"""Jina Reader — lecture d'une page en markdown (r.jina.ai). Pas un moteur."""

import logging
import re

import requests

from core.secrets import get_secret
from core.ssrf import validate_url_for_fetch

_URL = "https://r.jina.ai/"
logger = logging.getLogger("websearch-agent.jina")
_key_exhausted = False


def jina_read(
    url: str,
    max_chars: int = 3000,
    *,
    target_selector: str | None = None,
    return_format: str | None = None,
    timeout: float = 15.0,
) -> dict:
    global _key_exhausted
    key = (get_secret("JINA_API_KEY") or "").strip()
    if not validate_url_for_fetch(url)["safe"]:
        raise ValueError("URL refusee (SSRF)")
    base_headers = {"Accept": "text/plain"}
    if return_format:
        base_headers["X-Return-Format"] = return_format
    if target_selector:
        base_headers["X-Target-Selector"] = target_selector

    def _request(use_key: bool):
        headers = dict(base_headers)
        if use_key and key:
            headers["Authorization"] = f"Bearer {key}"
        return requests.get(_URL + url, timeout=timeout, headers=headers)

    use_key = bool(key) and not _key_exhausted
    resp = _request(use_key)
    if use_key and getattr(resp, "status_code", 200) == 402:
        _key_exhausted = True
        logger.warning("Jina 402 (solde epuise) — repli sans cle pour la suite")
        resp = _request(False)
    resp.raise_for_status()
    text = resp.text
    title = ""
    m = re.search(r"^Title:\s*(.+)$", text, re.M)
    if m:
        title = m.group(1).strip()
    return {"url": url, "title": title, "content": text[:max_chars]}
