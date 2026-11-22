"""
Routes RAG — /rag/search, /rag/status, /rag/corpora.

Le retrieval vit ici (une seule implementation pour tous les consommateurs) ;
l'injection dans le prompt reste chez le consommateur (NevaDots, cetas-lite...).

Auth : cle client obligatoire (scope `read`). Le retrieval est fail-open, mais
l'authentification ne l'est pas : un appelant non identifie recoit 401.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from routes.oauth import extract_and_verify_client, require_scope
from sources import corpus
from core.api_calls import note

logger = logging.getLogger("websearch-agent")
router = APIRouter(tags=["RAG"])

_EMPTY = {
    "corpusVersion": "unknown",
    "covered": False,
    "bm25Top": 0.0,
    "rerankTop": None,
    "hits": [],
}


class RagSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    limit: int = Field(3, ge=1, le=10)
    corpus: str | None = Field(None, max_length=200)


def _require_read(request: Request) -> None:
    """Exige une cle client valide avec le scope `read` (401/403 sinon)."""
    client = extract_and_verify_client(request)
    require_scope("read")(client)
    request.state.client = client


@router.post(
    "/rag/search",
    summary="Recherche dans le corpus local",
    description="Recherche hybride (FTS5 + rerank optionnel) dans les chunks du corpus. "
    "Renvoie les extraits et l'etat de couverture ; le consommateur decide de l'injection.",
)
async def rag_search(payload: RagSearchRequest, request: Request):
    _require_read(request)
    try:
        res = await run_in_threadpool(
            corpus.search, payload.query, payload.limit, payload.corpus
        )
        _ok = isinstance(res, dict)
        hits = (res.get("hits") if _ok else None) or []
        note(path="rag/search", results=len(hits), covered=bool(res.get("covered")) if _ok else None,
             sources=[{"source": str(h.get("corpus") or h.get("source") or payload.corpus or "corpus"),
                       "title": h.get("title") or h.get("path") or h.get("id")}
                      for h in hits if isinstance(h, dict)])
        return res
    except Exception as exc:  # fail-open
        logger.warning("rag_search: %s", exc)
        note(path="rag/search", results=0)
        return dict(_EMPTY)


@router.get(
    "/rag/status",
    summary="Etat de l'index corpus",
    description="Version du corpus, nombre de chunks, age de l'index, seuils actifs.",
)
async def rag_status(request: Request):
    _require_read(request)
    try:
        return await run_in_threadpool(corpus.status)
    except Exception as exc:  # fail-open
        logger.warning("rag_status: %s", exc)
        return {"corpusVersion": "unknown", "chunks": 0, "error": str(exc)}


@router.get(
    "/rag/corpora",
    summary="Liste des corpus indexes",
    description="Nom de chaque corpus et nombre de chunks, pour le filtre de recherche.",
)
async def rag_corpora(request: Request):
    _require_read(request)
    try:
        return {"corpora": await run_in_threadpool(corpus.corpora)}
    except Exception as exc:  # fail-open
        logger.warning("rag_corpora: %s", exc)
        return {"corpora": []}
