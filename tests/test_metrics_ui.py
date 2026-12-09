"""
Contrats du module Métriques : état honnête et trafic API visible.

Le module affichait une muraille de zéros avec un badge LIVE vert même quand
`/metrics` échouait, sans expliquer que les compteurs ne mesurent que les
sources web et l'agent depuis le démarrage.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADMIN = ROOT / "admin"


def _html() -> str:
    return (ADMIN / "index.html").read_text(encoding="utf-8")


def _metrics() -> str:
    return (ADMIN / "js" / "metrics.js").read_text(encoding="utf-8")


def _css() -> str:
    return (ADMIN / "premium.css").read_text(encoding="utf-8")


def _monitoring() -> str:
    return (ROOT / "core" / "monitoring.py").read_text(encoding="utf-8")


def _deepsearch() -> str:
    return (ROOT / "routes" / "deepsearch.py").read_text(encoding="utf-8")


def test_live_badge_only_green_after_a_successful_fetch():
    js = _metrics()
    assert "function setMetricsLive" in js
    assert "setMetricsLive(false" in js
    start = js.split("function startMetricsPolling", 1)[1].split("\nfunction ", 1)[0]
    assert "classList.add('connected')" not in start, \
        "le badge ne doit plus être vert avant un fetch réussi"
    assert 'id="metrics-live-text"' in _html()


def test_zero_state_is_explained():
    js = _metrics()
    html = _html()
    assert 'id="metrics-notice"' in html
    assert 'id="metrics-notice-desc"' in html
    assert "Aucune activité source/agent" in js
    assert "depuis le démarrage" in js
    assert "scanners" in js


def test_api_traffic_block_is_present_and_fed():
    html = _html()
    js = _metrics()
    for ident in (
        "metrics-traffic",
        "metrics-traffic-requests",
        "metrics-traffic-errors",
        "metrics-traffic-models",
        "metrics-traffic-cost",
        "metrics-traffic-routes",
    ):
        assert f'id="{ident}"' in html, ident
    assert "/admin/api/activity/overview?range=24h" in js
    assert "loadMetricsTraffic" in js


def test_metrics_expose_process_start_time():
    monitoring = _monitoring()
    assert "_STARTED_AT" in monitoring
    assert '"started_at"' in monitoring


def test_deepsearch_records_agent_metrics():
    js = _deepsearch()
    assert "agent_stats" in js
    assert "agent_stats.record(True" in js
    assert "agent_stats.record(False" in js


def test_metrics_ui_is_compact_on_mobile():
    css = _css()
    assert ".metrics-notice[hidden]" in css
    blocks = re.findall(r"@media\s*\(max-width:\s*640px\)\s*\{(.*?)\n\}", css, re.S)
    assert any(re.search(r"\.metrics-traffic-kpis\s*\{[^}]*repeat\(2,", b) for b in blocks), \
        "le bloc trafic doit passer en 2 colonnes sur mobile"
