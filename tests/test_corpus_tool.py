"""Tests de l'outil corpus_search (chat) : formatage, registre, branchement agent."""

from __future__ import annotations

import asyncio

import pytest

from core import prompts
from core import tools as core_tools
from sources import corpus_tool


def test_corpus_search_formate_les_hits(monkeypatch):
    monkeypatch.setattr(
        corpus_tool.corpus,
        "search",
        lambda query, limit=3: {
            "covered": True,
            "hits": [
                {
                    "title": "Fiche veille",
                    "snippet": "Extrait pertinent",
                    "corpus": "veille-ia",
                    "path": "veille-ia/a.md",
                }
            ],
        },
    )
    monkeypatch.setattr(
        corpus_tool.corpus,
        "sources_for_paths",
        lambda paths: {"veille-ia/a.md": "https://example.com/a"},
    )
    rows = corpus_tool.corpus_search("modeles open source", 3)
    assert len(rows) == 1
    row = rows[0]
    assert row["title"] == "Fiche veille"
    assert row["url"] == "https://example.com/a"
    assert row["snippet"] == "Extrait pertinent"
    assert row["source"] == "corpus"
    assert row["corpus"] == "veille-ia"
    assert row["path"] == "veille-ia/a.md"


def test_corpus_search_vide_si_non_couvert_ou_erreur(monkeypatch):
    monkeypatch.setattr(
        corpus_tool.corpus,
        "search",
        lambda query, limit=3: {"covered": False, "hits": [{"title": "x"}]},
    )
    assert corpus_tool.corpus_search("hors sujet") == []

    def broken(query, limit=3):
        raise RuntimeError("index absent")

    monkeypatch.setattr(corpus_tool.corpus, "search", broken)
    assert corpus_tool.corpus_search("sujet") == []
    assert corpus_tool.corpus_search("") == []


def test_outil_corpus_search_enregistre_et_dispatchable():
    assert "corpus_search" in core_tools.TOOLS_REGISTRY
    assert "corpus_search" in core_tools.TOOL_FUNCTIONS
    names = [tool["function"]["name"] for tool in core_tools.TOOLS]
    assert "corpus_search" in names
    entry = core_tools.TOOLS_REGISTRY["corpus_search"]
    assert entry["defaults"]["max_results"] == 5
    assert "corpus" in entry["description"].lower()
    assert core_tools.SOURCE_RELIABILITY["corpus_search"] > 0.5


def test_with_chat_tools_ajoute_corpus_sans_doublon(monkeypatch):
    monkeypatch.setattr(
        "sources.router._is_tool_disabled", lambda name: False
    )
    assert core_tools.with_chat_tools(["wikipedia_search"]) == [
        "wikipedia_search",
        "corpus_search",
    ]
    assert core_tools.with_chat_tools(["corpus_search"]) == ["corpus_search"]
    assert core_tools.with_chat_tools([]) == ["corpus_search"]
    monkeypatch.setattr("sources.router._is_tool_disabled", lambda name: True)
    assert core_tools.with_chat_tools(["wikipedia_search"]) == ["wikipedia_search"]


def test_prompt_liste_corpus_search_quand_fourni():
    text = prompts._get_system_prompt(["wikipedia_search", "corpus_search"])
    assert "corpus_search" in text


def test_run_agent_async_transmet_corpus_search(monkeypatch):
    import agent

    captured = {}

    async def fake_try_model(model_info, messages, routed_tools, request_id="", client=None, group=""):
        captured["tools"] = list(routed_tools)
        captured["prompt"] = messages[0]["content"]
        return "reponse"

    monkeypatch.setattr(agent, "route_query", lambda query: {
        "tools": ["wikipedia_search"],
        "level": 1,
        "group": "autre",
        "complexity_score": 10,
        "intents": [],
        "domains": [],
    })
    monkeypatch.setattr(agent, "_get_cached", lambda message, tools: None)
    monkeypatch.setattr(agent, "_set_cached", lambda message, tools, result: None)
    monkeypatch.setattr(agent, "_get_search_speed_config", lambda: {
        "model_count": 1, "timeout_multiplier": 1.0,
    })
    monkeypatch.setattr(agent, "_pick_random_models", lambda count=1, tier=1: [
        {"model": "fake/model", "timeout": 5.0, "tier": tier}
    ])
    monkeypatch.setattr(agent, "_get_system_prompt", lambda tools: "sys:" + ",".join(tools))
    monkeypatch.setattr(agent, "_try_model_async", fake_try_model)

    result = asyncio.run(agent.run_agent_async("question", request_id="test"))
    assert result["response"] == "reponse"
    assert captured["tools"] == ["wikipedia_search", "corpus_search"]
    assert "corpus_search" in captured["prompt"]
