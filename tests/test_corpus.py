"""
Tests du module corpus (RAG local) — porte de couverture, index, fail-open.

Aucun acces reseau : le reranker est desactive dans ces tests.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from sources import corpus


CHUNK_A = """---
id: demo/a
title: "Kimi K3 — fiche technique"
domain: modeles-ia
task: reference
keywords: ["kimi", "k3", "moonshot"]
---

Kimi K3 est un modele de Moonshot AI. Il propose un contexte long et un
raisonnement renforce. Les benchmarks publics le placent devant la generation
precedente sur le code et les mathematiques. Sa fenetre de contexte atteint
plusieurs centaines de milliers de tokens, et le modele est disponible via
plusieurs fournisseurs compatibles avec l'API OpenAI.
"""

CHUNK_B = """---
id: demo/b
title: "MikroTik — configuration VLAN"
domain: reseau
task: guide
keywords: ["mikrotik", "vlan", "routeros"]
---

Configuration des VLAN sur RouterOS : creation des interfaces bridge, des
profils de VLAN, et affectation des ports. Le guide couvre aussi le trunk et
l'acces, avec des exemples de commandes completes pour un deploiement.
"""

CHUNK_JUNK = """---
id: demo/junk
title: "🧠 **RECHERCHE**"
---

Court.
"""


@pytest.fixture()
def index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    root = tmp_path / "corpus"
    (root / "demo").mkdir(parents=True)
    (root / "demo" / "a.md").write_text(CHUNK_A, encoding="utf-8")
    (root / "demo" / "b.md").write_text(CHUNK_B, encoding="utf-8")
    (root / "demo" / "junk.md").write_text(CHUNK_JUNK, encoding="utf-8")
    (root / "INDEX.md").write_text("# index\n", encoding="utf-8")

    monkeypatch.setattr(corpus, "CORPUS_DIR", root)
    monkeypatch.setattr(corpus, "INDEX_PATH", tmp_path / "index.sqlite")
    monkeypatch.setattr(corpus, "RERANK_URL", "")
    monkeypatch.setattr(corpus, "RERANK_KEY", "")
    monkeypatch.setattr(corpus, "_ready", False)
    monkeypatch.setattr(corpus, "_chunks", 0)
    corpus.build_index(force=True)
    return corpus


def test_match_query_drops_stopwords():
    expr = corpus.build_match_query("Qu'est-ce que Kimi K3 et que vaut-il ?")
    assert " OR " in expr
    assert '"kimi k 3"' in expr
    assert "kimi" in expr
    for stopword in ("que", "est", "qu", "vaut"):
        assert '"%s"' % stopword not in expr


def test_match_query_caps_terms():
    expr = corpus.build_match_query("alpha beta gamma delta epsilon zeta eta theta")
    assert expr.count(" OR ") == 5  # 6 termes max


def test_parse_chunk_reads_frontmatter():
    parsed = corpus.parse_chunk(CHUNK_A)
    assert parsed["title"].startswith("Kimi K3")
    assert "moonshot" in parsed["keywords"]
    assert parsed["domain"] == "modeles-ia"
    assert "Moonshot AI" in parsed["body"]
    assert "---" not in parsed["body"]


def test_index_skips_junk_and_index_files(index):
    status = index.status()
    assert status["chunks"] == 2  # junk + INDEX.md ignores


def test_covered_on_relevant_query(index):
    result = index.search("Qu'est-ce que Kimi K3 ?", limit=3)
    assert result["covered"] is True
    assert result["hits"]
    assert "kimi" in result["hits"][0]["path"].lower() or "kimi" in result["hits"][0]["title"].lower()


def test_not_covered_on_offtopic(index):
    for query in ("recette de crêpes bretonnes", "quel temps fait-il à Paris"):
        result = index.search(query, limit=3)
        assert result["covered"] is False, query
        assert result["hits"] == []


def test_anchor_rejects_lexical_coincidence(index):
    # "mikrotik" est present dans le titre ; "crepes"/"tomates" nulle part.
    assert index.search("mikrotik vlan", limit=3)["covered"] is True
    assert index.search("mikrotik crepes tomates", limit=3)["covered"] is False


def test_ratio_gate_rejects_single_term_match(index):
    # 1 terme sur 3 = 0.33 < 0.5 : le chunk n'est pas une couverture.
    result = index.search("kimi introuvable ailleurs", limit=3)
    assert result["covered"] is False


def test_fail_open_when_corpus_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(corpus, "CORPUS_DIR", tmp_path / "absent")
    monkeypatch.setattr(corpus, "INDEX_PATH", tmp_path / "absent.sqlite")
    monkeypatch.setattr(corpus, "_ready", False)
    monkeypatch.setattr(corpus, "_chunks", 0)
    result = corpus.search("n'importe quoi", limit=3)
    assert result["covered"] is False
    assert result["hits"] == []


def test_bm25_uses_six_explicit_weights():
    from pathlib import Path as _Path
    source = _Path(corpus.__file__).read_text(encoding="utf-8")
    assert "bm25(chunks_fts, 3.0, 2.0, 1.0, 1.0, 1.0, 1.0)" in source
    assert "porte = AND" not in source


def test_status_shape(index):
    status = index.status()
    for key in (
        "corpusVersion",
        "chunks",
        "corpora",
        "corpusDir",
        "indexPath",
        "indexSizeBytes",
        "buildSeconds",
        "minRatio",
        "rerank",
    ):
        assert key in status


def test_clean_snippet_strips_markdown():
    raw = "## Titre\n\n**Kimi** [lien](https://x) et `code`.\n- puce"
    cleaned = corpus._clean_snippet(raw)
    assert cleaned.startswith("Titre")
    assert "##" not in cleaned and "**" not in cleaned and "`" not in cleaned
    assert "Kimi lien et code" in cleaned
    assert "• puce" in cleaned


def test_best_excerpt_keeps_table_row_and_header():
    """Une ligne de tableau entiere + son en-tete, sans la ligne voisine."""
    body = (
        "Intro.\n\n"
        "| Modèle | Contexte | Prix | Licence |\n"
        "|---|---|---|---|\n"
        "| Ling-3.0-flash | 256K | 0,075 / 0,22 | MIT |\n"
        "| Kimi K3 | 1M | 1,20 / 4,80 | Modified MIT |\n"
        "\n"
        "Kimi K3 vaut la peine pour le code.\n"
    )
    excerpt = corpus._best_excerpt(body, ["kimi", "k3", "vaut"])
    assert "Modèle" in excerpt
    assert "Kimi K3" in excerpt
    assert "1M" in excerpt and "1,20 / 4,80" in excerpt
    # La ligne de donnees du modele precedent ne doit pas etre aspiree.
    assert "Ling-3.0-flash" not in excerpt
    assert len(excerpt) <= 600


def test_best_excerpt_falls_back_to_body_without_match():
    assert corpus._best_excerpt("", ["kimi"]) == ""
    assert corpus._best_excerpt("Rien ici.", ["kimi"]) == "Rien ici."


def test_corpora_lists_counts(index):
    corpora = index.corpora()
    assert corpora == [{"corpus": "demo", "chunks": 2}]


def test_query_phrases_versionnés():
    assert corpus._query_phrases("GLM-5.3 est parmi les meilleurs") == ['"glm 5 3"']
    assert corpus._query_phrases("Kimi K3 et que vaut-il") == ['"kimi k 3"']
    assert corpus._query_phrases("DeepSeek-V4 vs Qwen3.8-Max") == [
        '"deepseek v 4"',
        '"qwen 3 8"',
    ]


def test_build_match_query_generique_sans_sujet():
    # Sans sujet : les mots génériques sont retirés -> pas de faux positif.
    assert corpus.build_match_query("est-il parmi les meilleurs") == ""
    # Nom versionné -> phrase exacte en tête.
    query = corpus.build_match_query("GLM-5.3 benchmark")
    assert query.startswith('"glm 5 3"')
    assert '"benchmark"' in query


def test_query_terms_ignore_versions_et_chiffres():
    terms = corpus._query_terms("GLM-5.3 benchmark 42")
    assert "glm" in terms and "benchmark" in terms
    assert "5" not in terms and "3" not in terms and "42" not in terms
