"""
Routes RAG — /rag/search et /rag/status.

Le retrieval vit ici (une seule implementation pour tous les consommateurs) ;
l'injection dans le prompt reste chez le consommateur (NevaDots, cetas-lite...).

Fail-open : toute erreur renvoie un resultat vide, jamais une 500.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field

from routes.oauth import extract_and_verify_client, require_scope
from sources import corpus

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


@router.post(
    "/rag/search",
    summary="Recherche dans le corpus local",
    description="Recherche hybride (FTS5 + rerank optionnel) dans les chunks du corpus. "
    "Renvoie les extraits et l'etat de couverture ; le consommateur decide de l'injection.",
)
async def rag_search(payload: RagSearchRequest, request: Request):
    client = extract_and_verify_client(request) if request else None
    if client:
        require_scope("read")(client)
    try:
        return await run_in_threadpool(
            corpus.search, payload.query, payload.limit, payload.corpus
        )
    except Exception as exc:  # fail-open
        logger.warning("rag_search: %s", exc)
        return dict(_EMPTY)


@router.get(
    "/rag/status",
    summary="Etat de l'index corpus",
    description="Version du corpus, nombre de chunks, age de l'index, seuils actifs.",
)
async def rag_status(request: Request):
    client = extract_and_verify_client(request) if request else None
    if client:
        require_scope("read")(client)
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
    client = extract_and_verify_client(request) if request else None
    if client:
        require_scope("read")(client)
    try:
        return {"corpora": await run_in_threadpool(corpus.corpora)}
    except Exception as exc:  # fail-open
        logger.warning("rag_corpora: %s", exc)
        return {"corpora": []}
