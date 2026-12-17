"""Fenetre horaire de collecte (par defaut nuit 22:00-08:00 Europe/Paris)."""

from __future__ import annotations

import logging
import os
import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

logger = logging.getLogger("websearch-agent.collect.window")

DEFAULT_START = "22:00"
DEFAULT_END = "08:00"
DEFAULT_TIMEZONE = "Europe/Paris"

_HHMM_RE = re.compile(r"^(\d{1,2}):(\d{2})$")


def parse_hhmm(value: str) -> int:
    """Convertit 'HH:MM' en minutes depuis minuit, ou leve ValueError."""
    match = _HHMM_RE.match((value or "").strip())
    if not match:
        raise ValueError(f"horaire invalide: {value!r}")
    hour = int(match.group(1))
    minute = int(match.group(2))
    if hour > 23 or minute > 59:
        raise ValueError(f"horaire invalide: {value!r}")
    return hour * 60 + minute


def _validate_timezone(name: str) -> str:
    ZoneInfo(name)
    return name


def window_from_env() -> dict[str, str]:
    """Lit COLLECT_WINDOW_START/END/TIMEZONE ; config invalide -> defauts."""
    env = os.environ
    start = (env.get("COLLECT_WINDOW_START") or DEFAULT_START).strip()
    end = (env.get("COLLECT_WINDOW_END") or DEFAULT_END).strip()
    tz_name = (env.get("COLLECT_TIMEZONE") or DEFAULT_TIMEZONE).strip()
    try:
        parse_hhmm(start)
        parse_hhmm(end)
        _validate_timezone(tz_name)
    except Exception as exc:
        logger.warning(
            "configuration fenetre de collecte invalide (%s/%s/%s): %s — defauts appliques",
            start, end, tz_name, exc,
        )
        return {"start": DEFAULT_START, "end": DEFAULT_END, "timezone": DEFAULT_TIMEZONE}
    return {"start": start, "end": end, "timezone": tz_name}


def _evaluate(
    now: datetime | None,
    start: str,
    end: str,
    tz_name: str,
) -> dict:
    start_min = parse_hhmm(start)
    end_min = parse_hhmm(end)
    zone = ZoneInfo(_validate_timezone(tz_name))
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    local = current.astimezone(zone)
    minute = local.hour * 60 + local.minute
    if start_min == end_min:
        allowed = True
    elif start_min < end_min:
        allowed = start_min <= minute < end_min
    else:
        allowed = minute >= start_min or minute < end_min
    return {
        "allowed": allowed,
        "start": start,
        "end": end,
        "timezone": tz_name,
        "local_time": local.isoformat(timespec="seconds"),
    }


def is_within_window(
    now: datetime | None = None,
    *,
    start: str | None = None,
    end: str | None = None,
    tz_name: str | None = None,
) -> bool:
    """Vrai si l'instant tombe dans la fenetre (debut inclus, fin exclue)."""
    cfg = window_from_env()
    try:
        return bool(_evaluate(
            now,
            start or cfg["start"],
            end or cfg["end"],
            tz_name or cfg["timezone"],
        )["allowed"])
    except Exception as exc:
        logger.warning("fenetre de collecte invalide (%s): defauts appliques", exc)
        return bool(_evaluate(
            now, DEFAULT_START, DEFAULT_END, DEFAULT_TIMEZONE
        )["allowed"])


def window_status(now: datetime | None = None) -> dict:
    """Etat detaille de la fenetre courante (pour le resume des collecteurs)."""
    cfg = window_from_env()
    try:
        return _evaluate(now, cfg["start"], cfg["end"], cfg["timezone"])
    except Exception as exc:
        logger.warning("fenetre de collecte invalide (%s): defauts appliques", exc)
        return _evaluate(now, DEFAULT_START, DEFAULT_END, DEFAULT_TIMEZONE)
