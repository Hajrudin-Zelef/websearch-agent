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

CHUNK_RECHERCHE_REEL = """---
id: demo/recherche-reelle
title: "Des écoles qui inspirent le changement : recherche sur les écoles modèles positives"
domain: demo
keywords: "ecoles, recherche"
---

# Des écoles qui inspirent le changement

Cette fiche est un vrai article qui parle de recherche sur les écoles modèles
positives en Côte d'Ivoire. Son corps est suffisamment long pour dépasser le
seuil minimal de l'index et être conservé malgré le mot recherche dans son titre.
"""

CHUNK_AGGREKO_ONDULEURS = """---
id: demo/aggreko
title: "Aggreko ajoute des onduleurs de 10 kW à 500 kW à son parc"
domain: demo
keywords: "aggreko, ups, batteries, parc"
---

# Aggreko ajoute des onduleurs

Aggreko a intégré des alimentations sans interruption et des onduleurs dans
son parc de location nord-américain. Les unités vont de 10 kW à 500 kW et
couvrent les serveurs et le matériel médical lors des coupures de courant.
"""


CHUNK_TABLEAU_GLM = """---
id: demo/tableau
title: "GLM-5.3 — besoins matériels (VRAM et RAM)"
keywords: "glm-5.3, vram, quantification"
domain: demo
role: reference
---

# GLM-5.3 — besoins matériels

| Quantification | Mémoire totale nécessaire (RAM + VRAM) |
|---|---|
| 1-bit | 223 GB |
| 2-bit | 239 GB |
| 8-bit | 810 GB |

La mémoire totale doit dépasser la taille du fichier quantifié d'une marge confortable.
"""

CHUNK_TITRE_SEUL = """---
id: demo/titre
title: "GLM-5.3 — présentation"
keywords: "glm-5.3, pense, penses, avis"
domain: demo
role: reference
---

# GLM-5.3 — présentation

GLM-5.3 est un modèle de 744 B de paramètres, 40 B actifs, avec un contexte de 1 M.
Il est orienté code et travail agentique, avec des poids ouverts publiés sur Hugging Face.
Ses gains viennent du post-entraînement, pas d'une nouvelle architecture de base.
"""


CHUNK_PRIX = """---
id: demo/prix
title: "Terra pricing"
domain: demo
role: reference
---

# Terra pricing

Terra est rapide et oriente agents. Prix par million de tokens ci-dessous.

| Modele | Entree | Sortie |
|---|---|---|
| Terra | $1.00 | $5.00 |
| Sol | $2.00 | $10.00 |

""" + "Contexte technique sans montant. " * 20



@pytest.fixture()
def index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    root = tmp_path / "corpus"
    (root / "demo").mkdir(parents=True)
    (root / "demo" / "a.md").write_text(CHUNK_A, encoding="utf-8")
    (root / "demo" / "b.md").write_text(CHUNK_B, encoding="utf-8")
    (root / "demo" / "junk.md").write_text(CHUNK_JUNK, encoding="utf-8")
    (root / "INDEX.md").write_text("# index\n", encoding="utf-8")

    monkeypatch.setattr(corpus, "CORPUS_DIR", root)
    # L'overlay reel (data/corpus-overlay) ne doit pas fuir dans le test.
    monkeypatch.setattr(corpus, "CORPUS_OVERLAY_DIR", tmp_path / "overlay")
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
    query = "alpha beta gamma delta epsilon zeta eta theta"
    assert len(corpus._query_terms(query)) == 6
    expr = corpus.build_match_query(query)
    assert expr.count(" OR ") == 5  # 6 termes max
    assert '"alpha"' in expr
    assert '"theta"' not in expr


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


@pytest.mark.parametrize("title", [
    "🧠 **RECHERCHE**",
    "🧠 **RESEARCH**",
    "🧠 RECHERCHE",
    "🧠 RESEARCH",
])
def test_placeholder_titles_exactes(title):
    assert corpus._is_placeholder_title(title) is True


def test_vrai_titre_avec_recherche_n_est_pas_placeholder():
    assert corpus._is_placeholder_title(
        "Des écoles qui inspirent le changement : recherche sur les écoles modèles positives"
    ) is False


def test_index_garde_titre_reel_avec_recherche_et_masque_placeholders(tmp_path, monkeypatch):
    body = CHUNK_RECHERCHE_REEL.split("---\n", 2)[2]
    placeholders = {
        f"p{idx}.md": f'---\nid: demo/p{idx}\ntitle: "{title}"\n---\n{body}'
        for idx, title in enumerate(
            ["🧠 **RECHERCHE**", "🧠 **RESEARCH**", "🧠 RECHERCHE", "🧠 RESEARCH"],
            start=1,
        )
    }
    _build_index(
        tmp_path,
        monkeypatch,
        {**placeholders, "reel.md": CHUNK_RECHERCHE_REEL},
    )
    assert corpus.status()["chunks"] == 1
    result = corpus.search("ecoles", limit=3)
    assert result["hits"]
    assert result["hits"][0]["path"] == "demo/reel.md"


@pytest.mark.parametrize(("singulier", "pluriel"), [
    ("onduleur", "onduleurs"),
    ("cacaoyer", "cacaoyers"),
    ("journal", "journaux"),
    ("cheval", "chevaux"),
    ("centrale", "centrales"),
    ("village", "villages"),
    ("serveur", "serveurs"),
    ("donnée", "données"),
    ("travail", "travaux"),
    ("formation", "formations"),
])
def test_number_variants_paires_francaises(singulier, pluriel):
    assert corpus._number_variants(singulier) == (pluriel,)
    assert corpus._number_variants(pluriel) == (singulier,)


@pytest.mark.parametrize("terme", [
    "cours", "cour", "temps", "temp", "corps", "corp",
    "windows", "window", "kubernetes",
])
def test_number_variants_invariables(terme):
    assert corpus._number_variants(terme) == ()
    assert corpus._expand_term(terme) == (terme,)


def test_number_variants_court_ou_non_alpha():
    assert corpus._number_variants("abc") == ()
    assert corpus._number_variants("a1bc") == ()


def test_expand_term_defaut_sans_variantes_pluriel():
    assert corpus._expand_term("onduleur") == ("onduleur",)
    assert corpus._expand_term("travail") == ("travail",)
    assert "model" in corpus._expand_term("modele")


def test_expand_term_variantes_pluriel_explicites():
    assert corpus._expand_term("onduleur", number_variants=True) == ("onduleur", "onduleurs")
    assert corpus._expand_term("travail", number_variants=True) == ("travail", "travaux")
    assert "model" in corpus._expand_term("modele", number_variants=True)


def test_build_match_query_variantes_pluriel_explicites():
    assert corpus.build_match_query("onduleur") == '"onduleur"'
    expr = corpus.build_match_query("onduleur", number_variants=True)
    assert '"onduleur"' in expr
    assert '"onduleurs"' in expr


def test_anchored_et_matched_terms_respectent_le_flag():
    title = "Aggreko ajoute des onduleurs de 10 kW"
    keywords = "aggreko, ups"
    body = "Aggreko installe des onduleurs dans son parc."
    terms = ["onduleur", "aggreko"]
    assert corpus._anchored(title, keywords, ["onduleur"]) is False
    assert corpus._anchored(title, keywords, ["onduleur"], number_variants=True) is True
    assert corpus._matched_terms(title, keywords, body, terms) == 1
    assert corpus._matched_terms(title, keywords, body, terms, number_variants=True) == 2


def test_recherche_onduleur_aggreko_trouve_le_pluriel(tmp_path, monkeypatch):
    _build_index(tmp_path, monkeypatch, {"aggreko.md": CHUNK_AGGREKO_ONDULEURS})
    calls: list[str] = []
    original = corpus._number_variants
    monkeypatch.setattr(
        corpus, "_number_variants",
        lambda term: (calls.append(term), original(term))[1],
    )
    result = corpus.search("onduleur Aggreko", limit=3)
    assert result["covered"] is True
    assert result["hits"]
    assert result["hits"][0]["path"] == "demo/aggreko.md"
    assert calls


def test_recherche_avec_hits_ne_lance_pas_le_secours(tmp_path, monkeypatch):
    _build_index(tmp_path, monkeypatch, {"aggreko.md": CHUNK_AGGREKO_ONDULEURS})
    baseline = corpus.search("Aggreko onduleurs", limit=3)
    assert baseline["hits"]
    calls: list[str] = []
    original = corpus._number_variants
    monkeypatch.setattr(
        corpus, "_number_variants",
        lambda term: (calls.append(term), original(term))[1],
    )
    result = corpus.search("Aggreko onduleurs", limit=3)
    assert calls == []
    assert result["hits"] == baseline["hits"]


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


def test_single_matched_term_is_not_coverage(index):
    # Ratio 0,5 (1 terme sur 2) mais « crêpes » est absent : pas une couverture.
    assert index.search("mikrotik crepes", limit=3)["covered"] is False


def test_small_talk_terms_are_stopwords():
    # Mesure 2026-11-21 : « Salur comment tu va? » couvrait un chunk GitHub
    # (« va » dans « vault ») et « Je m'appelle comment? » un fait divers.
    assert "va" not in corpus._query_terms("Salur comment tu va?")
    assert corpus._query_terms("Je m'appelle comment?") == []


def test_word_match_is_not_substring():
    assert corpus._anchored("obsidian-vault", "", ["va"]) is False
    assert corpus._anchored("mia-notes", "", ["ia"]) is False
    assert corpus._anchored("kimi-k3", "", ["kimi"]) is True


def test_fail_open_when_corpus_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(corpus, "CORPUS_DIR", tmp_path / "absent")
    monkeypatch.setattr(corpus, "INDEX_PATH", tmp_path / "absent.sqlite")
    monkeypatch.setattr(corpus, "_ready", False)
    monkeypatch.setattr(corpus, "_chunks", 0)
    result = corpus.search("n'importe quoi", limit=3)
    assert result["covered"] is False
    assert result["hits"] == []


def test_bm25_poids_explicites_avec_labels_fr():
    from pathlib import Path as _Path
    source = _Path(corpus.__file__).read_text(encoding="utf-8")
    assert "bm25(chunks_fts, 3.0, 2.0, 1.0, 1.0, 1.0, 1.0, 1.5)" in source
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


def test_best_excerpt_ignore_titre_et_navigation_lustre():
    """Le titre (qui matche les termes) ne doit pas produire un extrait vide de contenu."""
    body = (
        "# LFSCK Phase 3 - MDT-MDT Consistency High Level Design - Lustre Wiki\n\n"
        "# LFSCK Phase 3 - MDT-MDT Consistency High Level Design\n\n"
        "[Jump to navigation](https://wiki.lustre.org/page#mw-head)\n\n"
        "[Jump to search](https://wiki.lustre.org/page#searchInput)\n\n"
        "# Introduction\n\n"
        "Lustre has supported Distributed Namespace Environment (DNE) mode since "
        "the Lustre-2.4 release. LFSCK phase 3 verifies MDT-MDT consistency.\n"
    )
    terms = corpus._query_terms(
        "Que dit la documentation Lustre sur LFSCK Phase 3 et la cohérence MDT-MDT"
    )
    excerpt = corpus._best_excerpt(body, terms)
    assert "Jump to navigation" not in excerpt
    assert "Jump to search" not in excerpt
    assert "Lustre has supported" in excerpt
    assert "LFSCK phase 3" in excerpt


def test_best_excerpt_agrege_fragments_slides_frontier():
    """Sur des slides, agréger la ligne utile et sa suite au lieu de prendre le boilerplate."""
    body = (
        "# Frontier Architecture — Slingshot Dragonfly (OLCF)\n\n"
        "ORNL is managed by UT-Battelle LLC for the US Department of Energy\n"
        "Frontier’s Architecture\n"
        "Scott Atchley\n\n"
        "•Cray Slingshot network with\n"
        "dragonfly topology\n"
        "All water cooled, even DIMMS and NICs\n"
    )
    terms = corpus._query_terms(
        "Comment l'architecture Frontier de l'OLCF utilise-t-elle le réseau Slingshot Dragonfly"
    )
    excerpt = corpus._best_excerpt(body, terms)
    assert "ORNL is managed by" not in excerpt
    assert "Slingshot" in excerpt
    assert "dragonfly topology" in excerpt


def test_excerpt_is_usable():
    assert corpus.excerpt_is_usable(
        "LFSCK Phase 3 - MDT-MDT Consistency High Level Design - Lustre Wiki Jump to navigation",
        "LFSCK Phase 3 - MDT-MDT Consistency High Level Design - Lustre Wiki",
    ) is False
    assert corpus.excerpt_is_usable(
        "Frontier Architecture — Slingshot Dragonfly (OLCF) ORNL is managed by UT-Battelle LLC",
        "Frontier Architecture — Slingshot Dragonfly (OLCF)",
    ) is False
    assert corpus.excerpt_is_usable(
        "Lustre has supported Distributed Namespace Environment (DNE) mode since the Lustre-2.4 release.",
        "LFSCK Phase 3 - MDT-MDT Consistency High Level Design - Lustre Wiki",
    ) is True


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


CHUNK_ANCIENNE_VERSION = """---
id: demo/ancienne
title: "LMArena — Kimi K3 vs Fable 5"
domain: modeles-ia
task: reference
keywords: ["lmarena", "kimi", "fable"]
---

Sur LMArena, Kimi K3 atteint environ 1500 points et Fable 5 environ 1525
points en preference humaine. Le classement de septembre 2026 compare ces deux
modeles au meme niveau de preference, avec un ecart de vingt-cinq points
documente par les releves publics de la plateforme et repris par plusieurs
analystes independants du secteur.
"""

CHUNK_COMPARAISON = """---
id: demo/comparaison
title: "Benchmarks — Kimi K3 et Fable 5.1"
domain: modeles-ia
task: reference
keywords: ["benchmark", "kimi", "fable"]
---

Sur l'index Artificial Analysis v4.3, Claude Fable 5.1 et GPT-6 Astra sont a
53 points, tandis que Kimi K3 est a 43,8. La comparaison directe entre Kimi K3
et Fable 5.1 montre un ecart net sur le meme referentiel de raisonnement, et le
cout par tache reste plus eleve chez Anthropic que chez Moonshot pour un score
inferieur sur les evaluations de codage agentique publiees en septembre 2026.
"""


def _build_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, chunks: dict[str, str]):
    root = tmp_path / "corpus"
    (root / "demo").mkdir(parents=True)
    for name, text in chunks.items():
        (root / "demo" / name).write_text(text, encoding="utf-8")
    monkeypatch.setattr(corpus, "CORPUS_DIR", root)
    # L'overlay reel (data/corpus-overlay) ne doit pas fuir dans le test.
    monkeypatch.setattr(corpus, "CORPUS_OVERLAY_DIR", tmp_path / "overlay")
    monkeypatch.setattr(corpus, "INDEX_PATH", tmp_path / "index.sqlite")
    monkeypatch.setattr(corpus, "RERANK_URL", "")
    monkeypatch.setattr(corpus, "RERANK_KEY", "")
    monkeypatch.setattr(corpus, "_ready", False)
    monkeypatch.setattr(corpus, "_chunks", 0)
    corpus.build_index(force=True)
    return corpus


@pytest.fixture()
def index_versions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    return _build_index(
        tmp_path,
        monkeypatch,
        {"ancienne.md": CHUNK_ANCIENNE_VERSION, "comparaison.md": CHUNK_COMPARAISON},
    )


@pytest.fixture()
def index_ancienne_seulement(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    return _build_index(tmp_path, monkeypatch, {"ancienne.md": CHUNK_ANCIENNE_VERSION})


def test_query_entities_versionnees():
    assert corpus._query_entities("Kimi-K3 est au niveau de Fable 5.1") == [
        ["kimi", "k", "3"],
        ["fable", "5", "1"],
    ]
    assert corpus._query_entities("est-il parmi les meilleurs") == []


def test_ranking_prefere_le_document_qui_couvre_la_version(index_versions):
    result = index_versions.search("Kimi-K3 est au niveau de fable 5.1?", limit=2)
    assert result["covered"] is True
    assert result["hits"], "aucun extrait"
    assert "comparaison.md" in result["hits"][0]["path"]


def test_version_absente_du_corpus_non_couvert(index_ancienne_seulement):
    result = index_ancienne_seulement.search("Fable 5.1 sort quand?", limit=2)
    assert result["covered"] is False
    assert result["hits"] == []


CHUNK_FICHE_DATE = """---
id: demo/fiche
title: "Claude Fable 5.1 — fiche"
domain: modeles-ia
task: reference
keywords: ["fable", "fiche"]
---

Claude Fable 5.1 / Mythos 5.1 — full spec sheet. Released 2026-09-01. Meme
architecture que Mythos 5.1 avec des garde-fous differents, positionne sur le
codage agentique, l'analyse documentaire et le controle d'ordinateur. Les tarifs
publics suivent la grille Anthropic de septembre 2026.
"""

CHUNK_BENCH_SANS_DATE = """---
id: demo/bench
title: "Fable 5.1 benchmarks"
domain: modeles-ia
task: reference
keywords: ["fable", "benchmark"]
---

Fable 5.1 atteint 53 points sur l'index composite et 57,9 % sur Terminal-Bench
4.0. Les evaluations couvrent le codage agentique, le raisonnement generaliste
et la resolution de problemes, avec des ecarts serres face aux modeles ouverts
recents et un cout par tache nettement plus eleve que la moyenne du marche.
"""


CHUNK_CUTOFF_DATE = """---
id: demo/cutoff
title: "Fable 5.1 contexte et limites"
domain: modeles-ia
task: reference
keywords: ["fable", "contexte"]
---

Claude Fable 5.1 propose une fenetre de contexte d'un million de tokens et une
sortie maximale de 128K. Le modele est generalement disponible chez Anthropic,
et sa date de connaissance est fixee a juin 2026, alors que celle de GPT-6 Astra
remonte a avril 2026. Ces dates de coupure documentaire n'indiquent pas la date
de commercialisation du modele.
"""


@pytest.fixture()
def index_date(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    return _build_index(
        tmp_path,
        monkeypatch,
        {
            "fiche.md": CHUNK_FICHE_DATE,
            "bench.md": CHUNK_BENCH_SANS_DATE,
            "cutoff.md": CHUNK_CUTOFF_DATE,
        },
    )


def test_question_de_calendrier_prefere_la_date(index_date):
    result = index_date.search("Fable 5.1 sort quand?", limit=2)
    assert result["covered"] is True
    assert "fiche.md" in result["hits"][0]["path"]
    assert "2026-09-01" in result["hits"][0]["snippet"]


def test_knowledge_cutoff_n_est_pas_une_date_de_sortie(index_date):
    result = index_date.search("Fable 5.1 sort quand?", limit=3)
    snippets = " ".join(hit["snippet"] for hit in result["hits"])
    assert "juin 2026" not in result["hits"][0]["snippet"]
    assert "2026-09-01" in snippets

def test_extrait_prix_contient_le_montant(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Sur une question de prix, l'extrait doit porter le montant (pas le tableau nu)."""
    corpus = _build_index(tmp_path, monkeypatch, {"prix.md": CHUNK_PRIX})
    result = corpus.search("Quel est le prix de Terra par million de tokens ?", limit=1)
    assert result["covered"]
    snippet = result["hits"][0]["snippet"]
    assert "$1.00" in snippet or "1.00" in snippet


def test_best_excerpt_prix_unitaire_et_attribution_version():
    """Prix API : préférer le tarif par million de tokens rattaché à la version demandée."""
    title = "DeepSeek V4.1 Flash 1214 adds parallel tools at the same price"
    body = (
        f"# {title}\n\n"
        "## What does it cost, and what does a typical workload come to?\n\n"
        "The price did not move. DeepSeek's pricing page lists $0.30 per million input "
        "tokens on a cache miss, $0.006 on a cache hit and $1.20 per million output "
        "tokens during peak hours. Off-peak rates are exactly half: $0.15, $0.003 "
        "and $0.60.\n\n"
        "Because the price is unchanged, any gain in task success or time comes free. "
        "If 1214 finishes agent tasks in fewer turns, the bill per finished task could "
        "also fall.\n\n"
        "## How it compares with the closest rivals\n\n"
        "On list price it stays in the cheap tier. On this site's data, $0.30 and "
        "$1.20 sits above Claude Haiku 5.5 and GPT-6 Luna at $0.10 and $0.50 and well "
        "below MiniMax-M4 at $0.80 and $3.10. Among open-weights models, the 1017 "
        "build's index of 32 placed it behind Amazon Ergo (38) and Tencent Hy4 (35) "
        "but ahead of MiniMax-M3.1-Flash (29).\n"
    )
    query = "Quels sont les résultats et le prix API de DeepSeek V4.1-Flash-1214 sur Terminal-Bench ?"
    excerpt = corpus._best_excerpt(
        body,
        corpus._query_terms(query),
        entities=corpus._query_entities(query),
        prefer_prices=True,
        title=title,
    )
    assert "$0.30 per million input tokens" in excerpt
    assert "$1.20 per million output tokens" in excerpt
    assert "1214" in excerpt
    assert "1017 build's index" not in excerpt


def test_best_excerpt_prix_unitaire_prime_sur_exemple_peak():
    """Un exemple de coût « peak: $2.75 » ne doit pas masquer le tarif par million de tokens."""
    title = "DeepSeek V4.1-Flash-1214: 22 More Points on Terminal-Bench, Same API Price"
    body = (
        f"# {title}\n\n"
        "**The short version**\n\n"
        "*   DeepSeek shipped **DeepSeek-V4.1-Flash-1214** on December 14, 2026. "
        "It is live on the web app, the mobile app and the API.\n"
        "*   On DeepSeek's own benchmark table it goes from **39.2 to 61.1** on "
        "Terminal-Bench 4.1.\n"
        "*   The speed gain comes from **parallel tool calls**.\n"
        "*   The price sheet did not move. **$0.30 per million input tokens** on a "
        "cache miss, **$0.006** on a cache hit, **$1.20 per million output tokens** "
        "at peak, and half of that off-peak.\n\n"
        "Here is the full price sheet, straight from DeepSeek's pricing page. "
        "Prices are per million tokens, and off-peak is exactly half of peak.\n\n"
        "| Line item | Off-peak | Peak |\n"
        "| --- | --- | --- |\n"
        "| Input, cache hit | $0.003 | $0.006 |\n"
        "| Input, cache miss | $0.15 | $0.30 |\n"
        "| Output | $0.60 | $1.20 |\n\n"
        "*   **Flash-1214, peak:** $2.75\n"
        "*   **Flash-1214, off-peak:** $1.38\n"
    )
    query = "Quels sont les résultats et le prix API de DeepSeek V4.1-Flash-1214 sur Terminal-Bench ?"
    excerpt = corpus._best_excerpt(
        body,
        corpus._query_terms(query),
        entities=corpus._query_entities(query),
        prefer_prices=True,
        title=title,
    )
    assert "$0.30 per million input tokens" in excerpt
    assert "$1.20 per million output tokens" in excerpt
    assert "1214" in excerpt
    assert "$2.75" not in excerpt


CHUNK_FICHE_DATE_US = """---
id: demo/fiche-us
title: "Claude Fable 5.1 — fiche"
domain: modeles-ia
task: reference
keywords: ["fable", "fiche"]
---

Claude Fable 5.1 was released on September 1, 2026, with Anthropic committing
not to retire it before September 1, 2027. It followed the original Claude
Fable 5, which Anthropic launched in June 2026 alongside a restricted model
called Claude Mythos 5.
"""


def test_date_us_jour_mois_annee_reconnue(tmp_path, monkeypatch):
    """Le format US (September 1, 2026) est une date de sortie, pas June 2026."""
    idx = _build_index(tmp_path, monkeypatch, {"fiche.md": CHUNK_FICHE_DATE_US})
    result = idx.search("Fable 5.1 sort quand?", limit=1)
    assert result["covered"] is True
    assert "September 1, 2026" in result["hits"][0]["snippet"]


CHUNK_RANK = """---
id: demo/rank
title: "GPT-6.2 Astra — benchmarks"
domain: demo
task: reference
keywords: ["gpt", "astra"]
---

GPT-6.2 Astra is the latest model for agents and reasoning over long context.

| Modele | Intelligence Index | Prix |
|---|---|---|
| GPT-6.2 Astra | #2 Intelligence Index | $8 / $40 |
| GPT-6.1 Terra | #5 Intelligence Index | $1 / $5 |
"""


def test_extrait_classement_montre_le_rang(tmp_path, monkeypatch):
    """Sur une question de classement, l'extrait porte la ligne de rang."""
    idx = _build_index(tmp_path, monkeypatch, {"rank.md": CHUNK_RANK})
    result = idx.search("GPT-6.2 Astra est-il le meilleur ?", limit=1)
    assert result["covered"] is True
    assert "#2" in result["hits"][0]["snippet"]

def test_extrait_tableau_inclut_les_donnees(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """L'en-tete de tableau ne suffit pas : l'extrait doit porter la ligne de donnees."""
    corpus = _build_index(tmp_path, monkeypatch, {"tableau.md": CHUNK_TABLEAU_GLM})
    result = corpus.search("Quel est le poids en VRAM de GLM-5.3 ?", limit=1)
    assert result["covered"]
    snippet = result["hits"][0]["snippet"]
    assert "239" in snippet


def test_extrait_titre_ajoute_la_prose(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """Un titre retenu seul ne repond pas : la premiere phrase de prose suit."""
    corpus = _build_index(tmp_path, monkeypatch, {"titre.md": CHUNK_TITRE_SEUL})
    result = corpus.search("Que penses-tu de GLM-5.3 ?", limit=1)
    assert result["covered"]
    assert "744" in result["hits"][0]["snippet"]


CHUNK_ALIBABA_EN = """---
id: demo/alibaba
title: "Alibaba unit prepays $4.2 billion for AI computing amid US export scrutiny"
domain: actu-business
role: reference
keywords: ["export", "computing", "alibaba", "megaspeed", "companies"]
---

A Singapore subsidiary of Alibaba paid about $4.2 billion in advance to
Megaspeed and other companies to secure artificial intelligence infrastructure
in Southeast Asia. Such advance payments are common between data centre
companies and their customers, and Apex secured collateral rights over some of
the companies' assets.
"""


def test_requete_francaise_couvre_une_fiche_anglaise(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """« prépayé » / « calcul IA » doit retrouver une fiche anglophone (prepays / AI computing)."""
    idx = _build_index(tmp_path, monkeypatch, {"alibaba.md": CHUNK_ALIBABA_EN})
    result = idx.search("Combien Alibaba a prépayé pour du calcul IA ?", limit=1)
    assert result["covered"] is True
    assert result["hits"]
    assert "alibaba" in result["hits"][0]["path"]


def test_synonymes_ne_couvrent_pas_une_question_hors_sujet(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    idx = _build_index(tmp_path, monkeypatch, {"alibaba.md": CHUNK_ALIBABA_EN})
    for query in ("recette de crêpes bretonnes", "quel temps fait-il à Paris"):
        result = idx.search(query, limit=3)
        assert result["covered"] is False, query
        assert result["hits"] == []


# ─── Priorite au titre + mots de remplissage conversationnels ─────────────


def test_title_priority_surfaces_named_entity():
    """Le bruit conversationnel ne doit pas passer devant la fiche nommee."""
    from sources import corpus

    hits = [
        {"title": "§12. OpenAI (part 7)"},
        {"title": "What Is GPT-6 Astra? OpenAI's Flagship Model Explained"},
        {"title": "GPT-6.2 Astra Models - Comparison"},
    ]
    out = corpus._title_priority("gpt astra", hits)
    assert "Astra" in out[0]["title"]
    assert out[-1]["title"].startswith("§12")


def test_title_priority_is_stable_within_groups():
    from sources import corpus

    hits = [{"title": "Astra one"}, {"title": "autre chose"}, {"title": "Astra two"}]
    out = corpus._title_priority("astra", hits)
    assert [h["title"] for h in out] == ["Astra one", "Astra two", "autre chose"]


def test_title_priority_noop_without_title_match():
    from sources import corpus

    hits = [{"title": "alpha"}, {"title": "beta"}]
    assert corpus._title_priority("zeta", hits) == hits


def test_conversational_fillers_are_dropped():
    from sources import corpus

    for query in ("cherche gpt astra", "verifie sinon gpt astra", "bizzare pourtant gpt astra nest sortir"):
        terms = corpus._query_terms(query)
        assert "cherche" not in terms and "verifie" not in terms and "pourtant" not in terms
        assert "gpt" in terms and "astra" in terms


# ─── Priorite versionnee : 6.2 devant 6 quand la version est demandee ─────


def test_entity_priority_prefers_exact_version():
    from sources import corpus

    hits = [
        {"title": "How to Use GPT-6 Astra: Get Access in ChatGPT"},
        {"title": "OpenAI releases 'GPT-6.2 Astra' and 'GPT-6.2 Sol'"},
        {"title": "GPT-6.2 Astra Models - Comparison"},
    ]
    out = corpus._entity_priority("GPT-6.2 Astra", hits)
    assert "6.2" in out[0]["title"]
    assert "6.2" in out[1]["title"]
    assert out[2]["title"].startswith("How to Use GPT-6 Astra")


def test_entity_priority_keeps_stable_order_within_tiers():
    from sources import corpus

    hits = [
        {"title": "GPT-6.2 Astra one"},
        {"title": "GPT-6 Astra old"},
        {"title": "GPT-6.2 Astra two"},
        {"title": "Autre chose"},
    ]
    out = corpus._entity_priority("GPT-6.2 Astra", hits)
    assert [h["title"] for h in out] == [
        "GPT-6.2 Astra one", "GPT-6.2 Astra two", "GPT-6 Astra old", "Autre chose",
    ]


def test_entity_priority_noop_without_version():
    from sources import corpus

    hits = [{"title": "How to Use GPT-6 Astra"}, {"title": "GPT-6.2 Astra Models"}]
    assert corpus._entity_priority("gpt astra", hits) == hits


def test_entity_labels_are_readable():
    from sources import corpus

    assert corpus.entity_labels("que vaut GPT-6.2 Astra?") == ["gpt 6 2"]
    assert corpus.entity_labels("vaut gpt astra") == []


# ─── P3a : bavardage complementaire ──────────────────────────────────────


def test_extra_conversational_fillers_are_dropped():
    from sources import corpus

    assert corpus._query_terms("ete annoncer vaut gpt astra") == ["gpt", "astra"]
    for query, banned in (
        ("il parait que gpt 6 2 astra", "parait"),
        ("selon toi gpt astra", "selon"),
        ("raconte moi gpt astra", "raconte"),
        ("demande a gpt astra", "demande"),
        ("ca semble etre gpt astra", "semble"),
    ):
        assert banned not in corpus._query_terms(query)


# ─── P3b : familles de modeles et couverture multi-entites ───────────────


def test_model_families_detection():
    from sources import corpus

    assert corpus.model_families("compare gpt astra et qwen4") == ["gpt", "qwen"]
    assert corpus.model_families("chatgpt et gpt 6 2") == ["gpt"]
    assert corpus.model_families("quelle heure est-il") == []


def test_interleave_keeps_order_and_dedupes():
    from sources import corpus

    primary = [{"path": "a", "title": "A"}, {"path": "b", "title": "B"}]
    secondary = [[{"path": "x", "title": "X"}, {"path": "b", "title": "B"}]]
    out = corpus._interleave(primary, secondary, limit=4)
    paths = [h["path"] for h in out]
    assert paths[0] == "a"
    assert "x" in paths
    assert paths.count("b") == 1
    assert len(paths) <= 4


def test_search_multi_covers_second_family(monkeypatch):
    from sources import corpus

    calls = []

    def fake_search(query, limit=3, corpus_name=None):
        calls.append(query)
        if query.strip().lower().startswith("qwen"):
            return {"corpusVersion": "t", "covered": True, "bm25Top": 20.0, "rerankTop": None,
                    "hits": [{"path": "q1", "title": "Qwen 4 Max", "snippet": "s"},
                             {"path": "q2", "title": "Qwen4 pricing", "snippet": "s"}]}
        return {"corpusVersion": "t", "covered": True, "bm25Top": 12.0, "rerankTop": None,
                "hits": [{"path": "g1", "title": "GPT-6.2 Astra", "snippet": "s"},
                         {"path": "g2", "title": "Astra specs", "snippet": "s"}]}

    monkeypatch.setattr(corpus, "search", fake_search)
    res = corpus.search_multi("compare gpt astra et qwen4", 5)
    paths = [h["path"] for h in res["hits"]]
    assert any(p.startswith("q") for p in paths), paths
    assert any(p.startswith("g") for p in paths), paths
    # la famille nue « gpt » est combinee au sujet pour rester sur Astra
    assert any("astra" in call.lower() for call in calls), calls
    assert len(calls) >= 2
    assert res["covered"] is True


def test_search_multi_single_family_is_noop(monkeypatch):
    from sources import corpus

    calls = []

    def fake_search(query, limit=3, corpus_name=None):
        calls.append(query)
        return {"corpusVersion": "t", "covered": True, "bm25Top": 12.0, "rerankTop": None,
                "hits": [{"path": "g1", "title": "GPT-6.2 Astra", "snippet": "s"}]}

    monkeypatch.setattr(corpus, "search", fake_search)
    res = corpus.search_multi("gpt astra", 5)
    assert len(calls) == 1
    assert [h["path"] for h in res["hits"]] == ["g1"]


CHUNK_SUJET_BEAM = """---
id: demo/subject-beam
title: "Beam (Reflection AI)"
domain: subject
task: routing
role: canonical
keywords: ["beam", "reflection beam", "501b"]
aliases: ["Beam", "Reflection Beam", "Beam 1.0"]
---

Beam est un modele open-weight de Reflection AI. Il a ete annonce le 5 octobre
2026 et ses poids ont ete publies le 16 octobre 2026 sous licence Apache 2.0.
C'est un modele MoE de 501 milliards de parametres totaux et 23 milliards de
parametres actifs, avec un contexte allant jusqu'a un million de tokens.
"""

CHUNK_ARTICLE_BEAM = """---
id: demo/article-beam
title: "Beam benchmarks et prix"
domain: modeles-ia
task: reference
keywords: ["beam", "benchmark", "prix"]
---

Beam est un modele de Reflection AI. Beam atteint un score eleve sur les
benchmarks de code et de raisonnement. Beam est propose par plusieurs
fournisseurs. Beam est facture au token. Beam est disponible en open weights.
Beam est un modele MoE avec 501 milliards de parametres. Beam a un contexte
d'un million de tokens. Beam cible le codage agentique et les taches longues.
"""


def test_parse_chunk_merges_aliases_into_keywords():
    parsed = corpus.parse_chunk(CHUNK_SUJET_BEAM)
    lowered = parsed["keywords"].lower()
    assert "beam" in lowered
    assert "reflection beam" in lowered


def test_canonical_subject_card_ranks_first(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _build_index(
        tmp_path,
        monkeypatch,
        {"subject.md": CHUNK_SUJET_BEAM, "article.md": CHUNK_ARTICLE_BEAM},
    )
    result = corpus.search("Qu'est-ce que Beam de Reflection AI ?", limit=3)
    assert result["covered"] is True
    assert result["hits"][0]["path"] == "demo/subject.md"
    assert result["hits"][0]["is_canonical"] is True
    assert result["hits"][0]["subject"] == "Beam (Reflection AI)"
    assert "Beam" in result["hits"][0]["keywords"]


CHUNK_SUJET_GEMINI_OLD = """---
id: demo/subject-gemini
title: "Gemini 4 (Google)"
domain: subject
task: routing
role: canonical
keywords: ["gemini", "google", "model"]
---

Gemini 4 (Google) est un ancien modèle Gemini annoncé en 2025. Cette fiche
canonique décrit le modèle et ses variantes de la génération précédente.
"""

CHUNK_ARTICLE_GEMINI_FRESH = """---
id: demo/article-gemini-fresh
title: "Gemini Helium is available today, replacing Gemini 4 Hydrogen"
domain: actualite-ia
task: reference
keywords: ["gemini", "google", "model"]
---

Google announces a new model, Gemini Helium, available today. It replaces the
month-old Gemini 4 Hydrogen and improves performance while using fewer tokens.
This fresh article is a model release from Google and should answer the latest
model question with the newest facts.
"""


def _build_gemini_recency_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import sqlite3

    _build_index(
        tmp_path,
        monkeypatch,
        {
            "subject-gemini.md": CHUNK_SUJET_GEMINI_OLD,
            "article-gemini-fresh.md": CHUNK_ARTICLE_GEMINI_FRESH,
        },
    )
    conn = sqlite3.connect(str(tmp_path / "index.sqlite"))
    conn.execute(
        "UPDATE chunks SET updated_at=? WHERE path='demo/subject-gemini.md'",
        (1700000000.0,),
    )
    conn.execute(
        "UPDATE chunks SET updated_at=? WHERE path='demo/article-gemini-fresh.md'",
        (1797743900.0,),
    )
    conn.commit()
    conn.close()
    return corpus


def test_recherche_derniers_modeles_prefere_article_frais(tmp_path, monkeypatch):
    corpus = _build_gemini_recency_index(tmp_path, monkeypatch)
    result = corpus.search("Quels sont les derniers modèles Gemini annoncés ?", limit=2)
    assert result["covered"] is True
    assert result["hits"][0]["path"] == "demo/article-gemini-fresh.md"
    assert result.get("recencyMatch") is True


def test_recherche_google_modele_dernierement_prefere_article_frais(tmp_path, monkeypatch):
    corpus = _build_gemini_recency_index(tmp_path, monkeypatch)
    result = corpus.search("Google a fait sortir un modèle dernièrement ?", limit=2)
    assert result["covered"] is True
    assert result["hits"][0]["path"] == "demo/article-gemini-fresh.md"
    assert result.get("recencyMatch") is True


def test_query_entities_ignore_une_annee(tmp_path, monkeypatch):
    assert corpus._query_entities("Depuis 2025 il n'a pas sorti de modèle") == []


CHUNK_ZEPHYR = """---
id: demo/zephyr
title: "Zephyr Alpha"
domain: demo
task: reference
keywords: ["zephyr"]
---

Zephyr est un terme de test present dans ce chunk de demonstration. Ce chunk
contient suffisamment de texte pour depasser la longueur minimale et etre
indexe par FTS5. Zephyr revient ici pour homogeneiser le score BM25.
"""

CHUNK_ZEPHYR_BETA = """---
id: demo/zephyr-beta
title: "Zephyr Beta"
domain: demo
task: reference
keywords: ["zephyr"]
---

Zephyr est un terme de test present dans ce chunk de demonstration. Ce chunk
contient suffisamment de texte pour depasser la longueur minimale et etre
indexe par FTS5. Zephyr revient ici pour homogeneiser le score BM25.
"""


def _fts_snapshot(index_path: Path, query: str):
    import sqlite3

    conn = sqlite3.connect(str(index_path))
    rows = conn.execute(
        "SELECT c.path, bm25(chunks_fts, 3.0, 2.0, 1.0, 1.0, 1.0, 1.0, 1.5) AS score "
        "FROM chunks_fts JOIN chunks c ON c.id = chunks_fts.rowid "
        "WHERE chunks_fts MATCH ? ORDER BY c.path",
        ('"%s"' % corpus._query_terms(query)[0],),
    ).fetchall()
    conn.close()
    return [(str(path), float(score)) for path, score in rows]


def test_iter_base_chunks_est_trie(tmp_path, monkeypatch):
    monkeypatch.setattr(corpus, "CORPUS_DIR", tmp_path)
    demo = tmp_path / "demo"
    demo.mkdir()
    (demo / "z.md").write_text("z", encoding="utf-8")
    (demo / "a.md").write_text("a", encoding="utf-8")
    assert [p.name for p in corpus._iter_base_chunks()] == ["a.md", "z.md"]


def test_egalite_score_departagee_par_path(tmp_path, monkeypatch):
    _build_index(
        tmp_path,
        monkeypatch,
        {"zephyr_b.md": CHUNK_ZEPHYR_BETA, "zephyr_a.md": CHUNK_ZEPHYR},
    )
    result = corpus.search("zephyr", limit=2)
    assert [h["path"] for h in result["hits"]] == ["demo/zephyr_a.md", "demo/zephyr_b.md"]


def test_convention_signe_bm25_negative_et_bm25top_positif(tmp_path, monkeypatch):
    import sqlite3

    _build_index(
        tmp_path,
        monkeypatch,
        {"zephyr.md": CHUNK_ZEPHYR, "autre_a.md": CHUNK_A, "autre_b.md": CHUNK_B},
    )
    result = corpus.search("zephyr", limit=1)
    assert result["covered"] is True
    assert result["bm25Top"] > 0
    conn = sqlite3.connect(str(tmp_path / "index.sqlite"))
    raw = conn.execute(
        "SELECT bm25(chunks_fts, 3.0, 2.0, 1.0, 1.0, 1.0, 1.0, 1.5) "
        "FROM chunks_fts WHERE chunks_fts MATCH '\"zephyr\"' LIMIT 1"
    ).fetchone()[0]
    conn.close()
    assert raw < 0
    assert result["bm25Top"] == round(-raw, 3)


def test_rebuild_incremental_et_complet_memes_paths_ordre_scores(tmp_path, monkeypatch):
    _build_index(
        tmp_path,
        monkeypatch,
        {"zephyr_b.md": CHUNK_ZEPHYR_BETA, "zephyr_a.md": CHUNK_ZEPHYR},
    )
    (tmp_path / "corpus" / "demo" / "zephyr_c.md").write_text(CHUNK_ZEPHYR, encoding="utf-8")
    corpus.build_index()
    inc_scores = _fts_snapshot(tmp_path / "index.sqlite", "zephyr")
    inc_order = [h["path"] for h in corpus.search("zephyr", limit=5)["hits"]]

    for suffix in ("", "-wal", "-shm"):
        Path(str(tmp_path / "index.sqlite") + suffix).unlink(missing_ok=True)
    corpus.build_index(force=True)
    full_scores = _fts_snapshot(tmp_path / "index.sqlite", "zephyr")
    full_order = [h["path"] for h in corpus.search("zephyr", limit=5)["hits"]]

    assert [p for p, _ in inc_scores] == [p for p, _ in full_scores]
    assert inc_order == full_order
    assert len(inc_scores) == len(full_scores)
    for (_, a), (_, b) in zip(inc_scores, full_scores):
        assert abs(a - b) < 1e-9


def test_scoring_version_change_avec_ranking_version(monkeypatch):
    base = corpus._scoring_version()
    assert base == corpus._scoring_version()
    monkeypatch.setattr(corpus, "RANKING_VERSION", "test-bump")
    assert corpus._scoring_version() != base


def test_search_expose_quality_signals_relatifs(tmp_path, monkeypatch):
    _build_index(
        tmp_path,
        monkeypatch,
        {"zephyr.md": CHUNK_ZEPHYR, "autre_a.md": CHUNK_A, "autre_b.md": CHUNK_B},
    )
    result = corpus.search("zephyr alpha", limit=1)
    signals = result["qualitySignals"]
    assert signals["coverage"] == 1.0
    assert signals["anchored"] is True
    assert signals["entityMatched"] is False
    assert 0.0 <= signals["scoreRatio"] <= 1.0


def test_entity_pattern_accepte_variante_entre_version_et_build():
    pattern = corpus._entity_pattern(["deepseek", "v", "4", "1", "1214"])
    assert pattern.search(corpus._normalize("DeepSeek V4.1 Flash 1214 adds parallel tools"))
    assert pattern.search(corpus._normalize("DeepSeek-V4.1-Flash-1214"))
    assert not pattern.search(corpus._normalize("DeepSeek V4.1 Flash 1017"))


def test_query_phrases_ajoute_le_build_numerique():
    phrases = corpus._query_phrases("DeepSeek V4.1 1214")
    assert '"deepseek v 4 1 1214"' in phrases
    assert '"1214"' in phrases


def test_synonymes_fr_etendus_pour_les_echecs_calibration():
    assert "features" in corpus._expand_term("caracteristiques")
    assert "license" in corpus._expand_term("licence")
    assert "pricing" in corpus._expand_term("tarification")
    assert "context" in corpus._expand_term("contexte")


def test_query_phrases_ajoute_compose_hyphene_lettres():
    assert '"sd wan"' in corpus._query_phrases("Cisco Catalyst SD-WAN design guide")
    # Un compose avec chiffres reste porte par la phrase versionnee.
    assert '"deepseek v4"' not in corpus._query_phrases("DeepSeek-V4 vs Qwen3.8-Max")


def test_build_index_identite_index_et_hash(tmp_path, monkeypatch):
    _build_index(tmp_path, monkeypatch, {"zephyr.md": CHUNK_ZEPHYR})
    first = corpus.freshness()
    assert isinstance(first["indexRunId"], int) and first["indexRunId"] > 0
    assert len(first["indexHash"]) == 64
    assert first["scoringVersion"] == corpus._scoring_version()
    first_run = first["indexRunId"]

    stats = corpus.status()
    assert stats["indexRunId"] == first_run
    assert stats["indexHash"] == first["indexHash"]
    assert stats["scoringVersion"] == first["scoringVersion"]

    corpus.build_index(force=True)
    again = corpus.freshness()
    assert again["indexRunId"] > first_run
    assert again["indexHash"] == first["indexHash"]
    assert again["scoringVersion"] == first["scoringVersion"]

    (tmp_path / "corpus" / "demo" / "zephyr.md").write_text(
        CHUNK_ZEPHYR + "\nTexte supplementaire.\n", encoding="utf-8"
    )
    corpus.build_index()
    changed = corpus.freshness()
    assert changed["indexHash"] != first["indexHash"]


def test_migration_v2_ajoute_index_hash_et_scoring_version(tmp_path, monkeypatch):
    import sqlite3

    db = tmp_path / "old.sqlite"
    conn = sqlite3.connect(str(db))
    conn.execute("PRAGMA user_version=2")
    conn.execute(
        "CREATE TABLE index_runs ("
        "id INTEGER PRIMARY KEY, trigger TEXT NOT NULL DEFAULT 'manual', "
        "started_at REAL NOT NULL, seconds REAL NOT NULL DEFAULT 0, "
        "added INTEGER NOT NULL DEFAULT 0, updated INTEGER NOT NULL DEFAULT 0, "
        "removed INTEGER NOT NULL DEFAULT 0, chunks INTEGER NOT NULL DEFAULT 0, "
        "error TEXT NOT NULL DEFAULT '')"
    )
    conn.execute(
        "INSERT INTO index_runs(trigger, started_at, chunks) VALUES ('manual', 123.0, 7)"
    )
    conn.commit()
    corpus._migrate(conn)
    cols = {row[1] for row in conn.execute("PRAGMA table_info(index_runs)")}
    assert {"index_hash", "scoring_version"} <= cols
    assert conn.execute("PRAGMA user_version").fetchone()[0] == corpus.SCHEMA_VERSION
    row = conn.execute("SELECT trigger, chunks, index_hash, scoring_version FROM index_runs").fetchone()
    assert row == ("manual", 7, "", "")
    conn.close()
