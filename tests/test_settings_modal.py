"""Contrats du modal Paramètres (plein écran, sidebar, X)."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _html() -> str:
    return (ROOT / "admin" / "index.html").read_text(encoding="utf-8")


def _init() -> str:
    return (ROOT / "admin" / "js" / "init.js").read_text(encoding="utf-8")


def _css() -> str:
    return (ROOT / "admin" / "premium.css").read_text(encoding="utf-8")


def test_settings_is_a_fullscreen_dialog():
    html = _html()
    assert '<dialog class="settings-modal" id="settings-modal"' in html
    assert 'aria-modal="true"' in html
    assert 'id="settings-modal-x"' in html
    assert 'id="page-settings"' not in html, "la page ne doit plus exister"


def test_settings_content_moved_inside_the_dialog():
    html = _html()
    start = html.index('id="settings-modal"')
    end = html.index("</dialog>", start)
    block = html[start:end]
    for needle in ("settings-layout", "settings-sidebar", "settings-content", "settings-save-bar"):
        assert needle in block, needle


def test_nav_opens_the_modal_with_x_and_backdrop():
    init = _init()
    assert "function openSettingsModal" in init
    assert "function closeSettingsModal" in init
    assert "page === 'settings'" in init
    assert "openSettingsModal();" in init
    assert "modal.showModal()" in init
    assert "event.target === modal" in init


def test_modal_is_fullscreen_with_a_mobile_sidebar():
    css = _css()
    assert re.search(r"\.settings-modal\s*\{[^}]*height:\s*100dvh", css)
    assert re.search(r"\.settings-modal-x\s*\{[^}]*width:\s*44px", css)
    blocks = re.findall(r"@media\s*\(max-width:\s*768px\)\s*\{(.*?)\n\}", css, re.S)
    assert any(".settings-modal-body .settings-layout" in b and "flex-direction:row" in b for b in blocks), \
        "la sidebar doit rester verticale sur mobile"
    assert any(".settings-modal-body .settings-sidebar-nav" in b and "flex-direction:column" in b for b in blocks)
