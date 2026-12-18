"""Tests de sources/collect_fetch.py (sans reseau)."""

from __future__ import annotations

import pytest

from sources import collect_fetch as cf


class _Resp:
    def __init__(self, *, json_data=None, text="", status_error=None):
        self._json = json_data
        self.text = text
        self._error = status_error

    def raise_for_status(self):
        if self._error:
            raise self._error

    def json(self):
        return self._json


class _NoopLimiter:
    def __init__(self):
        self.calls = 0

    def wait(self):
        self.calls += 1


def test_wiki_api_url_extrait_langue_et_titre():
    assert cf.wiki_api_url("https://fr.wikipedia.org/wiki/Intelligence_artificielle") == (
        "fr",
        "Intelligence artificielle",
    )
    assert cf.wiki_api_url("https://en.wikipedia.org/wiki/Ada_Lovelace") == ("en", "Ada Lovelace")
    assert cf.wiki_api_url("https://fr.wikipedia.org/wiki/Sp%C3%A9cial:Recherche?search=x") is None
    assert cf.wiki_api_url("https://example.com/wiki/Test") is None


def test_fetch_wikipedia_utilise_api_officielle_native():
    seen = {}

    def fake_get(url, params=None, timeout=None, headers=None):
        seen["url"] = url
        seen["params"] = params
        return _Resp(json_data={"query": {"pages": {"1": {
            "title": "Startup",
            "extract": "Une startup est une jeune entreprise. " * 12,
        }}}})

    result = cf.fetch_wikipedia(
        "https://fr.wikipedia.org/wiki/Startup", get=fake_get
    )
    assert result is not None
    assert result["channel"] == "native"
    assert result["title"] == "Startup"
    assert "jeune entreprise" in result["content"]
    assert seen["url"] == "https://fr.wikipedia.org/w/api.php"
    assert seen["params"]["action"] == "query"
    assert seen["params"]["prop"] == "extracts"
    assert seen["params"]["titles"] == "Startup"


def test_extract_jina_body_retire_le_preambule():
    raw = (
        "Title: Exemple\n\nURL Source: https://example.com/\n\n"
        "Markdown Content:\nVoici le contenu utile.\n\nDeuxieme paragraphe."
    )
    assert cf.extract_jina_body(raw) == "Voici le contenu utile.\n\nDeuxieme paragraphe."
    assert cf.extract_jina_body("Texte direct") == "Texte direct"


def test_fetch_url_prefere_natif_wikipedia_sans_jina():
    jina_called = []
    limiter = _NoopLimiter()
    result = cf.fetch_url(
        "https://fr.wikipedia.org/wiki/Startup",
        validate=lambda url: {"safe": True, "reason": ""},
        wikipedia_fetcher=lambda url: {
            "url": url, "title": "Startup", "content": "Contenu natif. " * 20, "channel": "native",
        },
        jina_fetcher=lambda url: jina_called.append(url) or {"title": "", "content": ""},
        limiter=limiter,
    )
    assert result["channel"] == "native"
    assert not jina_called
    assert limiter.calls == 1


def test_fetch_url_repli_jina_si_wikipedia_echoue():
    def broken_wiki(url):
        raise RuntimeError("api down")

    result = cf.fetch_url(
        "https://fr.wikipedia.org/wiki/Startup",
        validate=lambda url: {"safe": True, "reason": ""},
        wikipedia_fetcher=broken_wiki,
        jina_fetcher=lambda url: {
            "title": "Startup",
            "content": (
                "Title: Startup\n\nURL Source: https://fr.wikipedia.org/wiki/Startup\n\n"
                "Markdown Content:\nUne startup est une jeune entreprise. " + "Details. " * 30
            ),
        },
        limiter=_NoopLimiter(),
    )
    assert result["channel"] == "jina"
    assert "jeune entreprise" in result["content"]
    assert "URL Source" not in result["content"]


def test_fetch_url_refuse_ssrf_avant_tout_appel():
    called = []
    with pytest.raises(cf.FetchError):
        cf.fetch_url(
            "http://127.0.0.1:8080/admin",
            validate=lambda url: {"safe": False, "reason": "IP privee"},
            wikipedia_fetcher=lambda url: called.append("wiki"),
            jina_fetcher=lambda url: called.append("jina"),
            limiter=_NoopLimiter(),
        )
    assert called == []


def test_fetch_url_document_brut_natif():
    seen = {}

    def fake_get(url, timeout=None, headers=None):
        seen["url"] = url
        return _Resp(text="# Titre\n\nUn document brut assez long. " * 5)

    result = cf.fetch_url(
        "https://raw.githubusercontent.com/org/repo/main/README.md",
        validate=lambda url: {"safe": True, "reason": ""},
        http_get=fake_get,
        jina_fetcher=lambda url: pytest.fail("Jina ne doit pas etre appele"),
        limiter=_NoopLimiter(),
    )
    assert result["channel"] == "native"
    assert seen["url"].endswith("README.md")
    assert "document brut" in result["content"]


def test_fetch_url_erreur_jina_leve_fetcherror():
    def broken_jina(url):
        raise RuntimeError("quota")

    with pytest.raises(cf.FetchError):
        cf.fetch_url(
            "https://example.com/page",
            validate=lambda url: {"safe": True, "reason": ""},
            jina_fetcher=broken_jina,
            limiter=_NoopLimiter(),
        )


def test_detect_block_page_captcha_et_garde_faux_positif():
    assert cf.detect_block_page(
        "Just a moment...",
        "Checking your browser before accessing example.com. Please wait.",
    )
    assert cf.detect_block_page(
        "Attention Required! | Cloudflare",
        "Please complete the security check to access the site.",
    )
    assert cf.detect_block_page("Verify you are human", "Please verify you are human.")
    assert cf.detect_block_page("请验证后继续...", "请验证后继续访问该页面")
    article = (
        "Cet article explique le fonctionnement des CAPTCHA et des defenses anti-robots. "
        "Un CAPTCHA demande parfois de verifier que vous etes humain. " * 120
    )
    assert cf.detect_block_page("Comment fonctionnent les CAPTCHA", article) == ""


def test_fetch_url_page_captcha_leve_blocked_error():
    with pytest.raises(cf.BlockedError):
        cf.fetch_url(
            "https://example.com/protege",
            validate=lambda url: {"safe": True, "reason": ""},
            jina_fetcher=lambda url: {
                "title": "Just a moment...",
                "content": (
                    "Title: Just a moment...\n\nMarkdown Content:\n"
                    "Checking your browser before accessing example.com. Please wait."
                ),
            },
            limiter=_NoopLimiter(),
        )


def test_fetch_url_http_403_blocked_mais_429_transitoire():
    class _HttpError(RuntimeError):
        def __init__(self, status_code):
            super().__init__(f"HTTP {status_code}")
            self.response = type("R", (), {"status_code": status_code})()

    def unauthorized(url):
        raise _HttpError(403)

    with pytest.raises(cf.BlockedError):
        cf.fetch_url(
            "https://example.com/protege",
            validate=lambda url: {"safe": True, "reason": ""},
            jina_fetcher=unauthorized,
            limiter=_NoopLimiter(),
        )

    def rate_limited(url):
        raise _HttpError(429)

    with pytest.raises(cf.FetchError) as excinfo:
        cf.fetch_url(
            "https://example.com/limite",
            validate=lambda url: {"safe": True, "reason": ""},
            jina_fetcher=rate_limited,
            limiter=_NoopLimiter(),
        )
    assert not isinstance(excinfo.value, cf.BlockedError)


NOISY_MARKDOWN = """[Skip to main content](#main)

Toggle main menu

*   [Home](https://example.com/)
*   [About](https://example.com/about)

# Gemini Titanium

Google a annonce Gemini Titanium, un modele de cybersecurite avec des benchmarks
et un acces restreint aux partenaires verifies. """ + ("Details techniques utiles. " * 20) + """

Advertisement - scroll for more content

## Featured
"""


def test_fetch_url_jina_nettoie_menu_et_envoie_selector_article():
    calls = []

    def fake_reader(url, **kwargs):
        calls.append(kwargs)
        return {"title": "Gemini Titanium", "content": NOISY_MARKDOWN}

    result = cf.fetch_url(
        "https://example.com/article",
        validate=lambda url: {"safe": True, "reason": ""},
        jina_reader_fn=fake_reader,
        limiter=_NoopLimiter(),
    )
    assert calls and calls[0].get("target_selector") == "article"
    assert result["channel"] == "jina"
    assert "Skip to main content" not in result["content"]
    assert "Toggle main menu" not in result["content"]
    assert "Advertisement" not in result["content"]
    assert "Gemini Titanium" in result["content"]


def test_fetch_url_repli_main_puis_html_trafilatura():
    calls = []
    long_text = "Contenu de l article apres extraction propre. " * 15
    html = (
        "<html><body><nav><a href='/'>Accueil</a><a href='/about'>A propos</a></nav>"
        f"<article><h1>Article propre</h1><p>{long_text}</p><p>{long_text}</p></article>"
        "<aside>Publicite</aside></body></html>"
    )

    def fake_reader(url, **kwargs):
        calls.append(kwargs)
        if kwargs.get("target_selector") == "article":
            return {"title": "Article", "content": "Court."}
        if kwargs.get("target_selector") == "main":
            return {"title": "Article", "content": "Encore court."}
        if kwargs.get("return_format") == "html":
            return {"title": "Article propre", "content": html}
        return {"title": "Article", "content": "defaut"}

    result = cf.fetch_url(
        "https://example.com/article",
        validate=lambda url: {"safe": True, "reason": ""},
        jina_reader_fn=fake_reader,
        limiter=_NoopLimiter(),
    )
    assert calls[0].get("target_selector") == "article"
    assert calls[1].get("target_selector") == "main"
    assert "target_selector" not in calls[2] and "return_format" not in calls[2]
    assert calls[3].get("return_format") == "html"
    assert "Contenu de l article" in result["content"]
    assert "Publicite" not in result["content"]
    assert "A propos" not in result["content"]


def test_fetch_url_rejette_article_hors_sujet_et_repli_main():
    calls = []
    related = (
        "### [Autre actualite Android](https://example.com/android)\n\n"
        "![Avatar auteur](https://example.com/avatar.png) Auteur Dec 17\n\n"
        "*   [Test produits](https://example.com/test)\n"
        "*   [Autre sujet](https://example.com/autre)\n"
    ) * 8
    real = (
        "Gemini Titanium est un modele de cybersecurite avec des benchmarks "
        "et un acces restreint aux partenaires verifies. " * 15
    )

    def fake_reader(url, **kwargs):
        calls.append(kwargs)
        if kwargs.get("target_selector") == "article":
            return {"title": "Gemini Titanium est le nouveau modele", "content": related}
        if kwargs.get("target_selector") == "main":
            return {"title": "Gemini Titanium est le nouveau modele", "content": real}
        return {"title": "Gemini Titanium", "content": "defaut"}

    result = cf.fetch_url(
        "https://example.com/article",
        validate=lambda url: {"safe": True, "reason": ""},
        jina_reader_fn=fake_reader,
        limiter=_NoopLimiter(),
    )
    assert calls[0].get("target_selector") == "article"
    assert calls[1].get("target_selector") == "main"
    assert "cybersecurite" in result["content"]
    assert "Autre actualite Android" not in result["content"]


def test_fetch_url_jina_422_selector_continue_vers_repli_defaut():
    class _Http422(RuntimeError):
        def __init__(self, message):
            super().__init__(message)
            self.response = type("R", (), {"status_code": 422})()

    calls = []
    real = (
        "Gemini Titanium est un modele de cybersecurite avec des benchmarks "
        "et un acces restreint aux partenaires verifies. " * 15
    )

    def fake_reader(url, **kwargs):
        calls.append(kwargs)
        if kwargs.get("target_selector"):
            raise _Http422(
                "AssertionFailureError: No content available for URL with target selector article"
            )
        if kwargs.get("return_format") == "html":
            raise _Http422("Unprocessable Entity")
        return {"title": "Gemini Titanium est un modele", "content": real}

    result = cf.fetch_url(
        "https://example.com/article",
        validate=lambda url: {"safe": True, "reason": ""},
        jina_reader_fn=fake_reader,
        limiter=_NoopLimiter(),
    )
    assert calls[0].get("target_selector") == "article"
    assert calls[1].get("target_selector") == "main"
    assert "target_selector" not in calls[2] and "return_format" not in calls[2]
    assert len(calls) == 3
    assert "cybersecurite" in result["content"]


def test_fetch_url_captcha_selector_leve_blocked_sans_repli():
    calls = []

    def fake_reader(url, **kwargs):
        calls.append(kwargs)
        return {
            "title": "Just a moment...",
            "content": "Checking your browser before accessing example.com. Please wait.",
        }

    with pytest.raises(cf.BlockedError):
        cf.fetch_url(
            "https://example.com/protege",
            validate=lambda url: {"safe": True, "reason": ""},
            jina_reader_fn=fake_reader,
            limiter=_NoopLimiter(),
        )
    assert len(calls) == 1


def test_default_limiter_reste_a_20_rpm_meme_avec_cle():
    limiter = cf.default_limiter()
    assert limiter.min_interval == 3.0


def test_rate_limiter_espace_les_appels():
    clock_value = [0.0]
    sleeps = []

    def fake_clock():
        return clock_value[0]

    def fake_sleep(seconds):
        sleeps.append(seconds)
        clock_value[0] += seconds

    limiter = cf.RateLimiter(3.0, clock=fake_clock, sleep=fake_sleep)
    limiter.wait()
    limiter.wait()
    limiter.wait()
    assert sleeps == [3.0, 3.0]
    assert clock_value[0] == 6.0
