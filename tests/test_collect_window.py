"""Tests de sources/collect_window.py (fenetre nocturne Europe/Paris)."""

from __future__ import annotations

from datetime import datetime, timezone

from sources import collect_window as cw


def _utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


def test_bornes_hiver_paris():
    # Hiver : Paris = UTC+1. Fenetre 22:00 -> 08:00.
    assert cw.is_within_window(_utc(2026, 12, 17, 20, 59), tz_name="Europe/Paris") is False
    assert cw.is_within_window(_utc(2026, 12, 17, 21, 0), tz_name="Europe/Paris") is True
    assert cw.is_within_window(_utc(2026, 12, 18, 6, 59), tz_name="Europe/Paris") is True
    assert cw.is_within_window(_utc(2026, 12, 18, 7, 0), tz_name="Europe/Paris") is False
    assert cw.is_within_window(_utc(2026, 12, 17, 12, 0), tz_name="Europe/Paris") is False


def test_bornes_ete_paris_dst():
    # Ete : Paris = UTC+2.
    assert cw.is_within_window(_utc(2026, 7, 15, 19, 59), tz_name="Europe/Paris") is False
    assert cw.is_within_window(_utc(2026, 7, 15, 20, 0), tz_name="Europe/Paris") is True
    assert cw.is_within_window(_utc(2026, 7, 16, 5, 59), tz_name="Europe/Paris") is True
    assert cw.is_within_window(_utc(2026, 7, 16, 6, 0), tz_name="Europe/Paris") is False


def test_fenetre_selon_env_et_status(monkeypatch):
    monkeypatch.setenv("COLLECT_WINDOW_START", "23:00")
    monkeypatch.setenv("COLLECT_WINDOW_END", "06:30")
    monkeypatch.setenv("COLLECT_TIMEZONE", "Europe/Paris")
    status = cw.window_status(_utc(2026, 12, 17, 22, 15))  # 23:15 Paris
    assert status["allowed"] is True
    assert status["start"] == "23:00"
    assert status["end"] == "06:30"
    assert status["timezone"] == "Europe/Paris"
    assert "2026-12-17T23:15:00" in status["local_time"]


def test_config_invalide_retombe_sur_defauts(monkeypatch):
    monkeypatch.setenv("COLLECT_WINDOW_START", "nimporte")
    monkeypatch.setenv("COLLECT_WINDOW_END", "99:99")
    monkeypatch.setenv("COLLECT_TIMEZONE", "Zone/Inexistante")
    cfg = cw.window_from_env()
    assert cfg == {"start": "22:00", "end": "08:00", "timezone": "Europe/Paris"}
    assert cw.is_within_window(_utc(2026, 12, 17, 21, 0)) is True


def test_parse_hhmm():
    assert cw.parse_hhmm("22:00") == 22 * 60
    assert cw.parse_hhmm("08:05") == 8 * 60 + 5
    for bad in ("24:00", "22:60", "abc", "2200"):
        try:
            cw.parse_hhmm(bad)
        except ValueError:
            continue
        raise AssertionError(f"{bad} aurait du lever ValueError")
