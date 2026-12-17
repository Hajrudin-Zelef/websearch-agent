"""Tests de sources/collect_format.py (formatage des chunks collectés)."""

from __future__ import annotations

import pytest

from sources import corpus
from sources import collect_format as fmt


LONG_CONTENT = (
    "Les modeles de langage evoluent rapidement et les equipes publient de "
    "nouveaux resultats chaque semaine. " * 6
)


def test_slugify_accents_et_punctuation():
    assert fmt.slugify("Étude : l'IA en 2026 !") == "etude-l-ia-en-2026"
    assert fmt.slugify("   ") == "chunk"


def test_canonical_url_normalise_et_retire_tracking():
    url = "HTTPS://www.Example.com:443/a/b/?utm_source=x&b=2&fbclid=zz#section"
    assert fmt.canonical_url(url) == "example.com/a/b?b=2"
    assert fmt.canonical_url("https://example.com/a/b") == "example.com/a/b"


def test_canonical_url_refuse_schema_invalide():
    with pytest.raises(ValueError):
        fmt.canonical_url("ftp://example.com/fichier")
    with pytest.raises(ValueError):
        fmt.canonical_url("pas une url")


def test_content_hash_ignore_espaces_et_sauts_de_ligne():
    left = fmt.content_hash("Bonjour   le\nmonde")
    right = fmt.content_hash("Bonjour le monde")
    assert left == right
    assert len(left) == 64


def test_derive_keywords_toujours_non_vide():
    words = fmt.derive_keywords("IA generative", "Les modeles generatifs progressent vite. " * 10)
    assert words
    assert len(words) <= 8
    assert "les" not in words
    assert fmt.derive_keywords("", "") == ["actualite"]


def test_derive_keywords_ignore_les_urls():
    words = fmt.derive_keywords(
        "Introduction a Python",
        "Voir https://docs.python.org/3/tutorial/ pour apprendre Python. "
        "Les boucles et fonctions sont utiles.",
    )
    assert "https" not in words
    assert "org" not in words
    assert "python" in words


def test_html_to_text_conserve_paragraphes_et_entites():
    html = "<p>Bonjour &amp; bienvenue.</p><p>Deuxieme <b>partie</b>.</p>"
    text = fmt.html_to_text(html)
    assert "Bonjour & bienvenue." in text
    assert "Deuxieme partie." in text
    assert "<" not in text


def test_build_chunk_markdown_frontmatter_enrichi_et_parsable():
    text = fmt.build_chunk_markdown(
        collection="collect-261217-urls",
        title="Article de test",
        content=LONG_CONTENT,
        source_url="https://example.com/article",
        channel="jina",
        fetched_at="2026-12-17T20:00:00Z",
        domain="example-com",
        section="Collecte URLs",
        keywords=["article", "test"],
    )
    assert text.startswith("---\n")
    for needle in (
        'fetched_at: "2026-12-17T20:00:00Z"',
        'content_hash: "',
        'fetch_channel: "jina"',
        'status: "ok"',
        'source: "https://example.com/article"',
    ):
        assert needle in text
    parsed = corpus.parse_chunk(text)
    assert parsed["title"] == "Article de test"
    assert parsed["source"] == "https://example.com/article"
    assert parsed["keywords"] == "article, test"
    assert parsed["role"] == "reference"
    assert parsed["section"] == "Collecte URLs"
    assert parsed["body"].startswith("# Article de test")
    ok, reason = fmt.validate_chunk_markdown(text)
    assert ok, reason
    assert fmt.content_hash(LONG_CONTENT) in text


def test_validate_refuse_corps_trop_court_et_frontmatter_absent():
    short = fmt.build_chunk_markdown(
        collection="collect-261217-urls",
        title="Court",
        content="Trop court.",
        source_url="https://example.com/c",
        channel="jina",
        domain="example-com",
        section="Collecte URLs",
        keywords=["court"],
    )
    ok, reason = fmt.validate_chunk_markdown(short)
    assert not ok
    assert "court" in reason
    ok, reason = fmt.validate_chunk_markdown("aucun frontmatter")
    assert not ok
    assert "frontmatter" in reason


def test_validate_refuse_statut_non_ok():
    text = fmt.build_chunk_markdown(
        collection="collect-261217-urls",
        title="Article",
        content=LONG_CONTENT,
        source_url="https://example.com/a",
        channel="native",
        domain="example-com",
        section="Collecte URLs",
        keywords=["article"],
    ).replace('status: "ok"', 'status: "failed"')
    ok, reason = fmt.validate_chunk_markdown(text)
    assert not ok
    assert "status" in reason


def test_dedup_proche_titre_et_debut_de_contenu():
    first = fmt.build_chunk_markdown(
        collection="c",
        title="Meme titre",
        content=LONG_CONTENT,
        source_url="https://example.com/a",
        channel="jina",
        domain="example-com",
        section="s",
        keywords=["k"],
    )
    second = fmt.build_chunk_markdown(
        collection="c",
        title="Meme titre",
        content=LONG_CONTENT,
        source_url="https://example.com/b",
        channel="jina",
        domain="example-com",
        section="s",
        keywords=["k"],
    )
    different = fmt.build_chunk_markdown(
        collection="c",
        title="Autre sujet",
        content="Un contenu totalement different sur la cuisine et les voyages. " * 8,
        source_url="https://example.com/c",
        channel="jina",
        domain="example-com",
        section="s",
        keywords=["k"],
    )
    a = corpus.parse_chunk(first)
    b = corpus.parse_chunk(second)
    c = corpus.parse_chunk(different)
    assert fmt.is_near_duplicate(a["title"], a["body"], b["title"], b["body"])
    assert not fmt.is_near_duplicate(a["title"], a["body"], c["title"], c["body"])
