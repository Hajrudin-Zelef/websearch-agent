"""Groupes de sources + rotation aleatoire par groupe.

Regle : un seul groupe travaille a la fois. Payant s'il a au moins une source
utilisable, sinon Gratuit (defaut). Autre/Data ne servent que sur intention.
"""

from __future__ import annotations

import random
import threading
import time

from core.circuit_breaker import circuit_breaker
from core.secrets import has_secret
from core.settings import _get_setting
from core.source_health import health
from sources import budget
from sources.registry import REGISTRY

GROUPS = ("payant", "gratuit", "data", "autre")
DEFAULT_GROUP = "gratuit"

# Sources sans cle : groupe par nature, non modifiable par l'utilisateur.
BUILTIN = {
    "datasets_search": "data",
    "wikipedia_search": "autre",
    "wikipedia_en_search": "autre",
    "research_search": "autre",
    "news_search": "autre",
}

_lock = threading.Lock()
_bags: dict[str, list[str]] = {}
_last: dict[str, str] = {}
_last_used: dict[str, dict] = {}


def group_of(tool: str) -> str:
    override = _get_setting("source_groups", tool, "") or ""
    if override in GROUPS:
        return override
    return BUILTIN.get(tool, DEFAULT_GROUP)


def _disabled() -> set[str]:
    from sources.router import _disabled_source_names
    return set(_disabled_source_names())


def usable(tool: str) -> bool:
    from sources.router import _SOURCE_API_KEYS as _SOURCE_VARS

    if tool in _disabled():
        return False
    meta = REGISTRY.get(tool)
    if meta is None:
        return False
    var = _SOURCE_VARS.get(tool)
    if var and not has_secret(var):
        return False
    if circuit_breaker.is_open(tool):
        return False
    if health.state(tool) == "down":
        return False
    return not budget.exhausted(tool)


def members(group: str) -> list[str]:
    return sorted(t for t in REGISTRY if group_of(t) == group and usable(t))


def active_group() -> str:
    return "payant" if members("payant") else "gratuit"


def pick(group: str) -> str | None:
    """Tire une source du groupe (rotation sans repetition) ou None."""
    pool = members(group)
    if not pool:
        return None
    with _lock:
        bag = [t for t in _bags.get(group, []) if t in pool]
        if not bag:
            bag = pool[:]
            random.shuffle(bag)
            last = _last.get(group)
            if len(bag) > 1 and bag[0] == last:
                bag.append(bag.pop(0))
        tool = bag.pop(0)
        _bags[group] = bag
        _last[group] = tool
        _last_used[group] = {"tool": tool, "at": time.time()}
    return tool


def peek(group: str) -> str | None:
    """Prochain tirage sans consommer la rotation (None si sac vide)."""
    with _lock:
        bag = [t for t in _bags.get(group, []) if t in members(group)]
        return bag[0] if bag else None


def last_used(group: str) -> dict | None:
    """Dernier provider servi pour le groupe + horodatage."""
    with _lock:
        entry = _last_used.get(group)
        return dict(entry) if entry else None


def reset() -> None:
    with _lock:
        _bags.clear()
        _last.clear()
        _last_used.clear()
