"""
Garde-fous de concurrence pour les routes couteuses.

`concurrency_slot` resserve une place selon le plan du client et traduit une
saturation en `429` avec `Retry-After` — jamais de blocage ni de crash.
"""

from __future__ import annotations

import contextlib
import logging

from fastapi import HTTPException

from core import plans
from core.concurrency import TooBusy, limiter

logger = logging.getLogger("websearch-agent.guards")


@contextlib.asynccontextmanager
async def concurrency_slot(client: dict | None, client_ip: str):
    plan = plans.for_client(client)
    key = f"client:{client['id']}" if client else f"ip:{client_ip}"
    try:
        await limiter.acquire(key, plan.concurrency)
    except TooBusy as exc:
        logger.warning(
            "saturation: %s (plan %s, limite %d) — 429",
            key, plan.name, plan.concurrency,
        )
        raise HTTPException(
            status_code=429,
            detail="Trop de requetes simultanees. Reessayez dans un instant.",
            headers={"Retry-After": "2"},
        ) from exc
    try:
        yield
    finally:
        limiter.release(key)


def require_feature(client: dict | None, feature: str) -> None:
    """Refuse une fonctionnalite non incluse dans le plan du client."""
    plan = plans.for_client(client)
    if not getattr(plan, feature, False):
        raise HTTPException(
            status_code=403,
            detail=f"Fonctionnalite '{feature}' non incluse dans le plan {plan.name}.",
        )
