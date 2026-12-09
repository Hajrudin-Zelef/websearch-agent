"""Contrats du collecteur de santé système (cgroup v2 + /proc)."""

from __future__ import annotations

from core import system_health as sh


def test_snapshot_shape(monkeypatch):
    monkeypatch.setattr(sh, "_ping_searxng", lambda: {"ok": None, "ms": None})
    snap = sh.snapshot()
    assert isinstance(snap, dict)
    for key in ("cpu", "memory", "disk", "temperature", "load", "threads",
                "fds", "pids", "concurrency", "deps", "uptime_s"):
        assert key in snap, key
    assert "port" in snap
    assert "pct" in snap["cpu"]
    assert "pct" in snap["memory"]
    assert "pct" in snap["disk"]
    assert "ok" in snap["deps"]["db"]


def test_values_are_plausible(monkeypatch):
    monkeypatch.setattr(sh, "_ping_searxng", lambda: {"ok": None, "ms": None})
    snap = sh.snapshot()
    for section in ("cpu", "memory", "disk"):
        pct = snap[section].get("pct")
        if pct is not None:
            assert 0 <= pct <= 100, (section, pct)
    temp = snap.get("temperature")
    if temp:
        assert 0 < temp["c"] < 150


def test_get_health_shape(monkeypatch):
    monkeypatch.setattr(sh, "_ping_searxng", lambda: {"ok": None, "ms": None})
    health = sh.get_health()
    assert "current" in health and "history" in health
    assert isinstance(health["history"], list)
    if health["history"]:
        point = health["history"][-1]
        for key in ("ts", "cpu", "memory", "disk", "temp"):
            assert key in point
