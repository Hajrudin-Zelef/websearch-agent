"""Tests de l'etat de sante des sources et de la politique de selection."""

from __future__ import annotations

import time

from core.source_health import SourceHealth
from sources.registry import is_slow
from sources.selection import select


# ─── Sante ────────────────────────────────────────────────────────────────


def test_unknown_source_is_unknown():
    health = SourceHealth()
    assert health.state("jamais_appele") == "unknown"


def test_success_sets_ok_and_resets():
    health = SourceHealth()
    health.record("searxng_search", "error")
    health.record("searxng_search", "ok", duration=0.3)
    assert health.state("searxng_search") == "ok"
    assert health.snapshot()["searxng_search"]["consecutive_failures"] == 0


def test_repeated_errors_mark_down():
    health = SourceHealth(down_threshold=3)
    for _ in range(3):
        health.record("github_search", "error", error_type="auth")
    assert health.state("github_search") == "down"
    assert health.snapshot()["github_search"]["last_error"] == "auth"


def test_repeated_empties_degrade_then_down():
    health = SourceHealth(down_threshold=3, empty_threshold=4)
    health.record("youtube_search", "empty")
    health.record("youtube_search", "empty")
    assert health.state("youtube_search") == "degraded"
    health.record("youtube_search", "empty")
    health.record("youtube_search", "empty")
    assert health.state("youtube_search") == "down"


def test_recovery_after_window():
    health = SourceHealth(down_threshold=1, recovery=0.01)
    health.record("exa_search", "error")
    assert health.state("exa_search") == "down"
    time.sleep(0.02)
    assert health.state("exa_search") == "unknown"


# ─── Selection ────────────────────────────────────────────────────────────


def _select(tools, level=1, max_n=4, **overrides):
    options = {
        "key_ok": lambda tool: True,
        "disabled": lambda tool: False,
        "circuit_open": lambda tool: False,
        "health": lambda tool: "ok",
        "budget_left": lambda tool: True,
        "slow": is_slow,
        "paid": None,
    }
    options.update(overrides)
    return select(tools, level, max_n, **options)


def test_select_keeps_order_and_caps():
    tools = ["tavily_search", "exa_search", "brave_search", "querit_search"]
    assert _select(tools, max_n=3) == tools[:3]


def test_select_excludes_disabled_and_without_key():
    tools = ["tavily_search", "github_search", "exa_search"]
    result = _select(
        tools,
        max_n=3,
        key_ok=lambda tool: tool != "github_search",
    )
    assert result == ["tavily_search", "exa_search"]


def test_select_excludes_open_circuit_and_down_health():
    tools = ["tavily_search", "exa_search", "brave_search"]
    result = _select(
        tools,
        max_n=3,
        circuit_open=lambda tool: tool == "tavily_search",
        health=lambda tool: "down" if tool == "exa_search" else "ok",
    )
    assert result == ["brave_search"]


def test_select_excludes_exhausted_budget():
    tools = ["tavily_search", "searxng_search"]
    result = _select(tools, max_n=2, budget_left=lambda tool: tool != "tavily_search")
    assert result == ["searxng_search"]


def test_select_skips_slow_sources_outside_deep_mode():
    tools = ["slow_search", "tavily_search"]
    slow = lambda tool: tool == "slow_search"
    assert _select(tools, level=2, max_n=2, slow=slow) == ["tavily_search"]
    assert _select(tools, level=3, max_n=2, slow=slow) == ["slow_search", "tavily_search"]


def test_select_degrades_gracefully_when_everything_is_down():
    tools = ["tavily_search", "exa_search"]
    result = _select(tools, max_n=2, health=lambda tool: "down")
    assert result == []


def test_select_caps_paid_sources_per_query():
    from sources.registry import is_paid

    tools = ["tavily_search", "exa_search", "brave_search", "searxng_search"]
    result = _select(tools, max_n=4, paid=is_paid)
    assert result == ["tavily_search", "exa_search", "searxng_search"]
