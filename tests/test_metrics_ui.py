"""
Contrats du module Métriques : une seule source de vérité (api_calls).

L'onglet « Temps réel » devient « Activité API » : il lit le même endpoint que
le dashboard (activité), couvre toutes les routes et toutes les apps, et ne
duplique plus les compteurs sources/agent/cache de l'ancien affichage.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADMIN = ROOT / "admin"


def _html() -> str:
    return (ADMIN / "index.html").read_text(encoding="utf-8")


def _pane() -> str:
    html = _html()
    start = html.index('id="mt-pane-live"')
    end = html.index("<!-- /mt-pane-live -->", start)
    return html[start:end]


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


def test_live_tab_uses_the_activity_overview():
    pane = _pane()
    js = _metrics()
    for ident in (
        "metrics-activity-kpis",
        "metrics-chart-requests",
        "metrics-chart-errors",
        "metrics-top-routes",
        "metrics-top-apps",
        "metrics-range",
    ):
        assert f'id="{ident}"' in pane, ident
    assert "/admin/api/activity/overview" in js
    assert "top.route" in js or ".route ||" in js
    assert "top.app" in js or ".app ||" in js
    assert "api('/metrics')" not in js, "l'ancien endpoint ne doit plus alimenter l'onglet"


def test_live_tab_has_no_duplicate_metric_blocks():
    pane = _pane()
    for legacy in (
        "metrics-traffic",
        "metrics-cards",
        "metrics-cache-hits",
        "metrics-origin-breakdown",
        "metrics-sources-table",
        "showMetricsDetail",
    ):
        assert legacy not in pane, f"bloc dupliqué encore présent : {legacy}"


def test_zero_state_explains_the_period():
    js = _metrics()
    assert 'id="metrics-notice"' in _html()
    assert 'id="metrics-notice-desc"' in _html()
    assert "Aucune requête API" in js
    assert "scanners" in js


def test_metrics_expose_process_start_time():
    monitoring = _monitoring()
    assert "_STARTED_AT" in monitoring
    assert '"started_at"' in monitoring


def test_deepsearch_records_agent_metrics():
    js = _deepsearch()
    assert "agent_stats" in js
    assert "agent_stats.record(True" in js
    assert "agent_stats.record(False" in js


def test_metrics_ui_keeps_compact_mobile_rules():
    css = _css()
    assert ".metrics-notice[hidden]" in css
    blocks = re.findall(r"@media\s*\(max-width:\s*640px\)\s*\{(.*?)\n\}", css, re.S)
    assert any(".metrics-notice" in b for b in blocks)
