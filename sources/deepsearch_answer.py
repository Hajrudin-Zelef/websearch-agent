"""
Synthese /deepsearch : sources corpus + web, reponse citee via OpenCode.

Le modele ne recoit que des extraits numerotes et doit citer [n]. Si l'appel
echoue, on renvoie une synthese extractive (les meilleurs extraits), jamais une
erreur bloquante.
"""

from __future__ import annotations

import logging
import re

from core import model_catalog
from core.opencode import client_for, reasoning_kwargs, session_id
from core.secrets import get_secret

logger = logging.getLogger("websearch-agent.deepsearch")

_SYSTEM = (
    "Tu es un assistant de recherche documentaire. Reponds UNIQUEMENT a partir des "
    "SOURCES fournies. Cite chaque affirmation avec [n] en utilisant uniquement les "
    "numeros presents. Si les sources ne permettent pas de repondre, dis-le "
    "explicitement. N'invente rien. Reponds en francais, de facon concise et structuree."
)

_CITATION = re.compile(r"\[(\d+)\]")


def build_sources(corpus_hits: list[dict], web_results: list[dict], limit: int = 12) -> list[dict]:
    sources: list[dict] = []
    for hit in corpus_hits or []:
        sources.append({
            "type": "corpus",
            "title": hit.get("title") or hit.get("path", ""),
            "path": hit.get("path", ""),
            "corpus": hit.get("corpus", ""),
            "snippet": (hit.get("snippet") or "")[:500],
        })
    for row in web_results or []:
        sources.append({
            "type": "web",
            "title": row.get("title", ""),
            "url": row.get("url", ""),
            "snippet": (row.get("snippet") or "")[:500],
            "origins": row.get("sources", []),
        })
    numbered = []
    for index, item in enumerate(sources[:limit], start=1):
        item = dict(item, id=index)
        numbered.append(item)
    return numbered


def _prompt(question: str, sources: list[dict]) -> list[dict]:
    lines = []
    for s in sources:
        origin = s.get("url") or f"{s.get('corpus','corpus')}:{s.get('path','')}"
        lines.append(f"[{s['id']}] ({s['type']}) {s.get('title','')} — {origin}\n{s.get('snippet','')}")
    body = "\n\n".join(lines) if lines else "(aucune source)"
    return [
        {"role": "system", "content": _SYSTEM},
        {"role": "user", "content": f"QUESTION:\n{question}\n\nSOURCES:\n{body}"},
    ]


def _validate_citations(answer: str, sources: list[dict]) -> str:
    valid = {s["id"] for s in sources}

    def _scrub(match):
        return match.group(0) if int(match.group(1)) in valid else ""

    return _CITATION.sub(_scrub, answer).strip()


def _extractive(question: str, sources: list[dict]) -> str:
    if not sources:
        return ""
    parts = [f"**Reponse extraite des sources** (synthese LLM indisponible) :"]
    for s in sources[:3]:
        label = s.get("url") or s.get("path", "")
        parts.append(f"[{s['id']}] {s.get('title','')} — {s.get('snippet','')} ({label})")
    return "\n\n".join(parts)


def _cost(model_id: str, usage) -> float:
    meta = model_catalog.resolve(model_id)
    prompt = int(getattr(usage, "prompt_tokens", 0) or 0)
    completion = int(getattr(usage, "completion_tokens", 0) or 0)
    return (prompt / 1_000_000) * float(meta.get("input_price", 0)) + \
           (completion / 1_000_000) * float(meta.get("output_price", 0))


async def synthesize(question: str, sources: list[dict], model_id: str | None = None,
                     client_id: str = "anon", thread_key: str = "deepsearch") -> dict:
    if not sources:
        return {"answer": "", "model": None, "usage": {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0},
                "fallback": False}
    meta = model_catalog.resolve(model_id)
    if not get_secret("OPENCODE_API_KEY"):
        return {"answer": _extractive(question, sources), "model": None,
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}, "fallback": True}
    try:
        client = client_for(meta["id"], 45.0, session_id(client_id, thread_key))
        text = ""
        finish = None
        for budget in (2500, 4000):
            response = await client.chat.completions.create(
                model=meta["id"],
                messages=_prompt(question, sources),
                max_tokens=budget,
                timeout=60,
                **reasoning_kwargs(meta["id"]),
            )
            finish = response.choices[0].finish_reason
            text = (response.choices[0].message.content or "").strip()
            if text:
                break
            logger.warning(
                "synthese vide (budget %d, finish %s), nouvel essai", budget, finish,
            )
        if not text:
            raise RuntimeError(f"reponse vide (finish={finish})")
        answer = _validate_citations(text, sources)
        usage = getattr(response, "usage", None)
        cost = _cost(meta["id"], usage)
        return {
            "answer": answer,
            "model": meta["id"],
            "usage": {
                "prompt_tokens": int(getattr(usage, "prompt_tokens", 0) or 0),
                "completion_tokens": int(getattr(usage, "completion_tokens", 0) or 0),
                "cost_usd": round(cost, 6),
            },
            "fallback": False,
        }
    except Exception as exc:
        logger.warning("synthese deepsearch echouee: %s", exc, exc_info=True)
        return {"answer": _extractive(question, sources), "model": None,
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0}, "fallback": True}
