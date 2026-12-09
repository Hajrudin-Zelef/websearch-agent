"""
Contrats UI mobile du corpus : navigation liste -> détail.

Sur téléphone, le lecteur (collection ou chunk) était rendu sous une liste
scrollable, hors écran : un tap semblait ne rien faire. Ces tests verrouillent
le passage en master-detail (la liste s'efface, le détail s'affiche, retour).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADMIN = ROOT / "admin"
MODULES = ADMIN / "js" / "corpus"


def _css() -> str:
    return (ADMIN / "corpus.css").read_text(encoding="utf-8")


def _module(name: str) -> str:
    return (MODULES / name).read_text(encoding="utf-8")


def _media_700(css: str) -> str:
    blocks = re.findall(r"@media\s*\(max-width:\s*700px\)\s*\{(.*?)\n\}", css, re.S)
    assert blocks, "aucun bloc @media(max-width:700px) dans corpus.css"
    return "\n".join(blocks)


def test_mobile_split_hides_list_when_detail_is_open():
    rules = _media_700(_css())
    assert re.search(
        r"\.corpus-split\.has-selection\s*>\s*:first-child\s*\{\s*display:\s*none",
        rules,
    ), "la liste doit s'effacer quand le détail est ouvert"


def test_back_button_is_mobile_only():
    css = _css()
    assert re.search(r"\.corpus-back\s*\{\s*display:\s*none", css), ".corpus-back doit être masqué sur desktop"
    assert re.search(r"\.corpus-back\s*\{\s*display:\s*inline-flex", _media_700(css)), \
        ".corpus-back doit apparaître sur mobile"


def test_mobile_tables_fit_without_horizontal_scroll():
    rules = _media_700(_css())
    assert re.search(r"\.corpus-table\s*\{\s*min-width:\s*0", rules), \
        "la table ne doit plus forcer 620px sur mobile"
    for rule in (
        r"#corpus-panel-collections[^{]*nth-child\(n\+3\)",
        r"#corpus-panel-explorer[^{]*nth-child\(2\)",
        r"#corpus-panel-explorer[^{]*nth-child\(3\)",
    ):
        assert re.search(rule, rules), f"colonnes secondaires non masquées : {rule}"


def test_reader_is_not_capped_on_mobile():
    rules = _media_700(_css())
    assert re.search(r"\.corpus-reader\s*\{[^}]*max-height:\s*none", rules), \
        "le lecteur ne doit plus être limité à 100vh sur mobile"


def test_reveal_and_back_helpers_exist():
    state = _module("state.js")
    assert "function corpusRevealDetail" in state
    assert "function corpusDetailBack" in state


def test_collections_reveals_detail_on_success_and_error():
    js = _module("collections.js")
    assert js.count("corpusRevealDetail(panel)") >= 2, \
        "le détail doit être révélé après succès et après erreur"
    assert "corpusDetailBack(this)" in js


def test_explorer_reveals_detail_and_has_back_button():
    js = _module("explorer.js")
    assert "corpusRevealDetail(panel)" in js
    assert "corpusDetailBack(this)" in js


def test_switching_tab_resets_mobile_detail_state():
    state = _module("state.js")
    body = state.split("function corpusSwitchTab", 1)[1].split("\nfunction ", 1)[0]
    assert "has-selection" in body, "un changement d'onglet doit refermer le détail mobile"
