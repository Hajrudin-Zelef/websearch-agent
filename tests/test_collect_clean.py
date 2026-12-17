"""Tests de sources/collect_clean.py (nettoyage du contenu collecte)."""

from __future__ import annotations

from sources import collect_clean as cc


def test_clean_markdown_retire_navigation_pubs_et_pied():
    raw = """[Skip to main content](#main)

Toggle main menu

*   [Home](https://example.com/)
*   [About](https://example.com/about)
*   [Contact](https://example.com/contact)
*   [](https://twitter.com/example)

# Mon article

Premier paragraphe utile avec un [lien en ligne](https://example.com/source) conserve.

Deuxieme paragraphe avec du contenu important pour le corpus.

Advertisement - scroll for more content

![Image 7: Publicite](https://ads.example.com/x.jpg)

## Featured

### from Example

*   [Autre article](https://example.com/autre)
"""
    clean = cc.clean_markdown_content(raw)
    assert "Skip to main content" not in clean
    assert "Toggle main menu" not in clean
    assert "Home" not in clean
    assert "Advertisement" not in clean
    assert "Publicite" not in clean
    assert "## Featured" not in clean
    assert "Autre article" not in clean
    assert "# Mon article" in clean
    assert "[lien en ligne](https://example.com/source)" in clean
    assert "Deuxieme paragraphe" in clean


def test_clean_markdown_retire_zero_width_et_images_seules():
    raw = "Texte\u200b utile.\n\n![une image](https://example.com/img.png)\n\nSuite."
    clean = cc.clean_markdown_content(raw)
    assert "\u200b" not in clean
    assert "![une image]" not in clean
    assert "Texte utile." in clean and "Suite." in clean


def test_extract_main_content_html_supprime_nav_et_pub():
    article = (
        "<p>Google a annonce Gemini Titanium, un modele dedie a la cybersecurite "
        "avec de nouveaux benchmarks et un acces restreint aux partenaires verifies.</p>"
        "<p>Le modele est disponible via l API et CodeMender pour les infrastructures "
        "critiques, avec un prix de six dollars par million de tokens en entree.</p>"
        "<p>Les equipes internes comme Chrome l ont utilise pour trouver des "
        "vulnerabilites dans une base de code C++ multi-processus.</p>"
    ) * 3
    html = (
        "<html><head><title>Test</title></head><body>"
        "<nav><a href='/'>Accueil</a><a href='/about'>A propos</a>"
        "<a href='/contact'>Contact</a></nav>"
        f"<article><h1>Gemini Titanium</h1>{article}</article>"
        "<aside>Publicite pour un autre produit</aside>"
        "<footer>Tous droits reserves</footer></body></html>"
    )
    clean = cc.extract_main_content(html)
    assert "Gemini Titanium" in clean
    assert "cybersecurite" in clean
    assert "Publicite pour un autre produit" not in clean
    assert "A propos" not in clean
    assert "Tous droits reserves" not in clean


def test_is_noisy_content_detecte_menus_mais_pas_article_propre():
    noisy = (
        "Skip to main content\n\nToggle social menu\n\n"
        + "*   [Home](https://example.com/)\n*   [About](https://example.com/a)\n" * 20
        + "Advertisement - scroll for more content\n"
    )
    assert cc.is_noisy_content(noisy) is True
    clean = (
        "# Article\n\n" + "Contenu redactionnel propre et detaille sur un sujet technique. " * 20
    )
    assert cc.is_noisy_content(clean) is False
