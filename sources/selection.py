"""
Politique de selection des sources.

Filtre les candidats selon : desactivation, cle API, circuit breaker, sante,
budget quotidien et classe de latence (les sources lentes sont reservees au mode
profond). L'ordre d'entree (score du routeur) est preserve.
"""

from __future__ import annotations

from typing import Callable, Iterable

SLOW_MIN_LEVEL = 3
MAX_PAID_PER_QUERY = 2


def select(
    tools: Iterable[str],
    level: int,
    max_n: int,
    *,
    key_ok: Callable[[str], bool],
    disabled: Callable[[str], bool],
    circuit_open: Callable[[str], bool],
    health: Callable[[str], str],
    budget_left: Callable[[str], bool],
    slow: Callable[[str], bool],
    paid: Callable[[str], bool] | None = None,
    max_paid: int | None = MAX_PAID_PER_QUERY,
) -> list[str]:
    selected: list[str] = []
    paid_used = 0
    for tool in tools:
        if len(selected) >= max_n:
            break
        if disabled(tool) or not key_ok(tool):
            continue
        if circuit_open(tool):
            continue
        if health(tool) == "down":
            continue
        if not budget_left(tool):
            continue
        if level < SLOW_MIN_LEVEL and slow(tool):
            continue
        if paid is not None and max_paid is not None and paid(tool):
            if paid_used >= max_paid:
                continue
            paid_used += 1
        selected.append(tool)
    return selected
