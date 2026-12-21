"""Etiquettes FR : prompt, nettoyage, selection, validateur (faux client IA)."""

from __future__ import annotations

import json

from sources import fr_labeling as fl

EN_BODY = (
    "The UniFi Network controller manages the access points and the switches "
    "for the whole site. It shows the clients that are connected and the "
    "traffic on each port, and it can update the firmware of every device "
    "from a single page. The dashboard is available for the administrators "
    "and the settings are saved on the controller itself."
)
FR_BODY = (
    "Le controleur gere les points d'acces et les commutateurs du site. "
    "Il affiche les clients connectes et le trafic sur chaque port, et il "
    "peut mettre a jour le micrologiciel de tous les equipements depuis une "
    "seule page. Le tableau de bord est disponible pour les administrateurs "
    "et les parametres sont enregistres sur le controleur."
)


def test_prompt_versionne_temperature_zero_et_nettoyage():
    body = (
        "---\ntitle: Secret frontmatter\n---\n"
        "# Titre\n\n" + EN_BODY + "\n\n```bash\nrm -rf /secret\n```\n\n"
        "| col | val |\n|---|---|\n| a | b |\n\n"
        "Le cafÃ© est fermÃ©, lâ€™utilisateur attend."
    )
    prompt = fl.build_prompt("UniFi Network guide", body)
    assert prompt["prompt_version"] == fl.PROMPT_VERSION
    assert prompt["temperature"] == 0
    text = prompt["system"] + prompt["user"]
    assert "Secret frontmatter" not in text
    assert "rm -rf" not in text
    assert "| col |" not in text
    # Mojibake repare uniquement dans le texte envoye a l'IA.
    assert "café" in text and "cafÃ©" not in text
    assert "l'utilisateur" in text
    for vague in ("sécurité", "réseau", "données"):
        assert vague in prompt["system"]  # interdits nommes dans le prompt
    assert "title_fr" in prompt["system"]
    assert "keywords_fr" in prompt["system"]
    assert "summary_fr" in prompt["system"]


def test_corps_plafonne_8000():
    prompt = fl.build_prompt("Titre", EN_BODY + " word" * 5000)
    assert len(prompt["user"]) <= 8000 + 500  # titre + balises + corps plafonne
    assert len(fl.clean_body("word " * 5000)) <= 8000


def test_selection_langue_du_texte_et_exclusion_holdout():
    rows = [
        # Titre FR mais texte EN : a etiqueter (langue du texte).
        {"path": "a/en.md", "title": "Guide du controleur", "body": EN_BODY},
        {"path": "a/fr.md", "title": "UniFi Network guide", "body": FR_BODY},
        {"path": "a/holdout.md", "title": "UniFi Network", "body": EN_BODY},
        {"path": "a/acceptable.md", "title": "UniFi Network", "body": EN_BODY},
    ]
    selected = fl.select_candidates(rows, {"a/holdout.md", "a/acceptable.md"})
    assert [row["path"] for row in selected] == ["a/en.md"]


def test_exclusions_holdout_expected_et_acceptable(tmp_path):
    holdout = tmp_path / "holdout-v4.json"
    holdout.write_text(json.dumps({"questions": [
        {"expected_paths": ["x/a.md"], "acceptable_paths": ["x/b.md"]},
        {"expected_paths": [], "acceptable_paths": []},
    ]}), encoding="utf-8")
    assert fl.load_holdout_exclusions(holdout) == {"x/a.md", "x/b.md"}


def _valid_label():
    return {
        "title_fr": "UniFi Network : gérer les points d'accès du site",
        "keywords_fr": [
            "UniFi Network", "points d'accès", "commutateurs",
            "mise à jour du micrologiciel", "tableau de bord",
            "clients connectés",
        ],
        "summary_fr": (
            "Le contrôleur UniFi Network gère les points d'accès et les "
            "commutateurs du site. Il affiche les clients connectés et "
            "permet la mise à jour du micrologiciel de tous les équipements."
        ),
    }


def test_generateur_avec_faux_client():
    seen = {}

    def fake_client(prompt):
        seen.update(prompt)
        return json.dumps(_valid_label(), ensure_ascii=False)

    fiche = {"path": "a/en.md", "title": "UniFi Network guide",
             "body": EN_BODY, "sha256": "abc123"}
    label = fl.generate_label(fake_client, fiche, model="fake-model")
    assert seen["temperature"] == 0
    assert label["path"] == "a/en.md"
    assert label["source_sha256"] == "abc123"
    assert label["model"] == "fake-model"
    assert label["prompt_version"] == fl.PROMPT_VERSION
    assert label["title_fr"].startswith("UniFi Network")
    assert 5 <= len(label["keywords_fr"]) <= 10
    assert label["generated_at"].endswith("Z")


def test_validateur_rejette_les_ecarts():
    title = "UniFi Network guide"
    assert fl.validate_label(_valid_label(), title) == []

    bad = _valid_label(); bad["keywords_fr"] = bad["keywords_fr"][:4]
    assert any("mots-cles" in e for e in fl.validate_label(bad, title))

    bad = _valid_label(); bad["keywords_fr"][1] = "réseau"
    assert any("vague" in e for e in fl.validate_label(bad, title))

    bad = _valid_label(); bad["summary_fr"] = "Une seule phrase."
    assert any("phrases" in e for e in fl.validate_label(bad, title))

    bad = _valid_label()
    bad["title_fr"] = "Gérer les points d'accès"
    bad["keywords_fr"] = ["points d'accès", "commutateurs", "micrologiciel",
                          "tableau de bord", "clients connectés"]
    bad["summary_fr"] = (
        "Le contrôleur gère les points d'accès et les commutateurs du site. "
        "Il affiche les clients connectés et les équipements du réseau local."
    )
    assert any("UniFi" in e for e in fl.validate_label(bad, title))

    bad = _valid_label()
    bad["summary_fr"] = (
        "The controller manages the access points and the switches for the "
        "site. It shows the clients that are connected on each port."
    )
    assert any("francais" in e for e in fl.validate_label(bad, title))


def test_reponse_non_json_rejetee():
    def fake_client(prompt):
        return "Voici l'etiquette : pas du JSON"

    fiche = {"path": "a/en.md", "title": "UniFi Network guide", "body": EN_BODY}
    try:
        fl.generate_label(fake_client, fiche, model="fake")
    except ValueError as exc:
        assert "JSON" in str(exc)
    else:
        raise AssertionError("une reponse non JSON doit etre rejetee")


def test_validateur_v2_casse_slugs_et_phrases_robustes():
    # Casse differente acceptee, au moins 1 nom distinctif dans les mots-cles.
    label = _valid_label()
    assert fl.validate_label(label, "UNIFI NETWORK GUIDE") == []
    # Titre slug : aucun nom exige tel quel.
    assert fl.validate_label(
        label, "fr-review-hpe-proliant-dl560-gen11-review-664217b8"
    ) == []
    # Versions et domaines ne comptent pas comme fins de phrase.
    label = _valid_label()
    label["summary_fr"] = (
        "Le contrôleur UniFi Network en version 7.4.1 gère les points "
        "d'accès du site, par ex. via Quay.io et Z.ai. Il affiche les "
        "clients connectés sur chaque port du réseau local."
    )
    assert fl.validate_label(label, "UniFi Network guide") == []
    # Acronyme generique traduit : pas exige tel quel.
    label = _valid_label()
    assert fl.validate_label(label, "AI TV URLs overview") == []
    # Fragments hexadecimaux type hash : jamais exiges dans les mots-cles.
    label = _valid_label()
    assert fl.validate_label(label, "configuration a86d1f48") == []
    assert fl.validate_label(label, "guide fbc0e6d") == []
    assert fl.validate_label(label, "search-860e772b") == []
    assert fl.validate_label(label, "edoc1100144753-a6a73ccf") == []
    # Pluriels generiques : pas exiges tels quels.
    assert fl.validate_label(label, "LLMs CVEs AIs GPUs overview") == []
    # Le singulier reste distinctif : VLAN seul dans le titre est exige.
    errors = fl.validate_label(label, "From Kali (GUEST VLAN)")
    assert any("mots-cles" in e for e in errors)
    label = _valid_label()
    label["keywords_fr"] = ["VLAN", "Kali", "pentest", "HSRP", "RSTP"]
    assert fl.validate_label(label, "From Kali (GUEST VLAN)") == []
    # Acronyme generique present dans les mots-cles : il suffit, meme si
    # un autre nom distinctif du titre n'y est pas.
    label = _valid_label()
    label["keywords_fr"] = ["observabilité LLM", "Datadog", "agents IA",
                            "revue de code", "DASH 2026"]
    assert fl.validate_label(
        label, "Observabilité des LLM : 6 leçons du CTO de Datadog") == []
    # Un vrai nom distinctif reste exige malgre un hash a cote.
    label = _valid_label()
    label["keywords_fr"] = ["points d'accès", "commutateurs", "micrologiciel",
                            "tableau de bord", "clients connectés"]
    errors = fl.validate_label(label, "UniFi Network a86d1f48")
    assert any("mots-cles" in e for e in errors)
    # Aucun nom distinctif dans les mots-cles : rejet.
    label = _valid_label()
    label["keywords_fr"] = ["points d'accès", "commutateurs", "micrologiciel",
                            "tableau de bord", "clients connectés"]
    errors = fl.validate_label(label, "UniFi Network guide")
    assert any("mots-cles" in e for e in errors)


def test_validateur_sources_medias_et_sigles_generiques():
    label = _valid_label()
    # Noms de sources/medias : jamais exiges dans les mots-cles.
    assert fl.validate_label(label, "SiliconANGLE TechCrunch to5Mac") == []
    # Sigles generiques : jamais exiges seuls.
    assert fl.validate_label(label, "AM PM US CEO IPO") == []
    # Un vrai nom distinctif reste exige a cote d'une source.
    label = _valid_label()
    label["keywords_fr"] = ["points d'accès", "commutateurs", "micrologiciel",
                            "tableau de bord", "clients connectés"]
    errors = fl.validate_label(label, "UniFi Network via TechCrunch")
    assert any("mots-cles" in e for e in errors)


def test_validateur_rejette_ip_privees():
    for ip in ("10.10.10.1", "192.168.1.1", "172.16.0.50", "172.31.255.1"):
        label = _valid_label()
        label["summary_fr"] += f" L'interface {ip} relie les deux sites."
        label["summary_fr"] = label["summary_fr"].replace(
            "UniFi Network", "UniFi Network", 1)
        errors = fl.validate_label(label, "UniFi Network guide")
        assert any("IP privee" in e for e in errors), ip
    # IP publique et version a 4 nombres hors plages privees : acceptees.
    label = _valid_label()
    label["summary_fr"] = (
        "Le contrôleur UniFi Network gère les points d'accès du site "
        "via 8.8.8.8 et la version 172.32.0.1 du micrologiciel. Il "
        "affiche les clients connectés sur chaque port du réseau local."
    )
    assert fl.validate_label(label, "UniFi Network guide") == []
