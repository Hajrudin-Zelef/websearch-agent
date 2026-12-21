"""Etiquettes FR pour fiches EN : prompt, selection, generation, validation.

Etape 3 du chantier rag-fr-labels : aucun appel IA reel ici, le client est
injecte (faux client en test, vrai client a l'etape 4 pilote). Aucune cle
API dans ce module. Le mojibake est repare uniquement dans le texte envoye
a l'IA, jamais dans l'index ni dans les fichiers du corpus.
"""

from __future__ import annotations

import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

PROMPT_VERSION = "fr-labels-v2"
MAX_BODY_CHARS = 8000

# Termes interdits seuls comme mot-cle (trop vagues pour discriminer).
VAGUE_KEYWORDS = frozenset({
    "securite", "reseau", "ia", "technologie", "donnees", "solution",
    "solutions", "systeme", "logiciel", "informatique", "outil", "outils",
    "service", "services", "plateforme", "gestion", "performance",
})

# Reparation mojibake UTF-8 relu en cp1252/latin-1, formes longues d'abord.
# Appliquee uniquement au texte envoye a l'IA.
_MOJIBAKE_TABLE: tuple[tuple[str, str], ...] = (
    ("â€™", "'"), ("â€˜", "'"), ("â€œ", "«"), ("â€�", "»"),
    ("â€“", "–"), ("â€”", "—"), ("â€¦", "…"), ("â€¢", "•"),
    ("â‚¬", "€"), ("â„¢", "™"), ("â€", '"'), ("â¢", "•"),
    ("Ã©", "é"), ("Ã¨", "è"), ("Ãª", "ê"), ("Ã«", "ë"),
    ("Ã ", "à"), ("Ã¢", "â"), ("Ã§", "ç"), ("Ã´", "ô"),
    ("Ã®", "î"), ("Ã¯", "ï"), ("Ã¹", "ù"), ("Ã»", "û"),
    ("Ã¼", "ü"), ("Ã¶", "ö"), ("Ã¤", "ä"), ("ÃŸ", "ß"),
    ("Ã±", "ñ"), ("Ã³", "ó"), ("Ã­", "í"), ("Ã¡", "á"),
    ("Ã‰", "É"), ("Ãˆ", "È"), ("Ã‡", "Ç"), ("Ã€", "À"),
    ("Ã”", "Ô"), ("ÃŽ", "Î"),
    ("Â¶", "¶"), ("Â·", "·"), ("Â©", "©"), ("Â®", "®"),
    ("Â°", "°"), ("Â±", "±"), ("Âµ", "µ"), ("Â«", "«"),
    ("Â»", "»"), ("Â ", " "),
)

_SYSTEM_PROMPT = """Tu produis une étiquette française pour une fiche technique en anglais, \
destinée à un moteur de recherche dont les questions arrivent en français.

Réponds UNIQUEMENT avec un objet JSON strict, sans texte autour, sans bloc de code :
{"title_fr": "...", "keywords_fr": ["...", "..."], "summary_fr": "..."}

Règles :
- title_fr : titre en français, précis, qui nomme le sujet réel de la fiche.
- keywords_fr : 5 à 10 mots-clés précis en français, jamais plus de 10 : \
compte-les avant de répondre. Le premier mot-clé est le nom exact du \
produit ou de l'entité principale de la fiche : produits, technologies, \
actions, termes techniques français usuels (ex. "points d'accès", \
"mise à jour du micrologiciel", "sauvegarde incrémentale").
- Interdit d'utiliser seuls des termes vagues : sécurité, réseau, IA, \
technologie, données, solution. Un terme vague n'est accepté que combiné à \
un terme précis (ex. "sécurité des points d'accès").
- summary_fr : exactement 2 ou 3 phrases en français, jamais 4 : compte \
les points finaux avant de répondre (les versions comme 7.4.1 ne comptent \
pas comme des phrases). Elles disent ce que la fiche contient et à quoi \
elle sert.
- Les noms de produits, commandes et versions sont conservés tels quels, \
jamais traduits (ex. UniFi Network, kubectl, 12.4), et le produit principal \
apparaît dans title_fr et dans les mots-clés. En revanche les termes \
génériques se traduisent (AI -> IA, TV -> téléviseur, URLs -> URL).
- Si le titre est un slug technique (mots séparés par des tirets, code de \
section, hash) ou un titre tout en majuscules, ignore sa forme : nomme le \
sujet réel d'après le corps, avec la casse normale des noms (MikroTik, \
Microsoft), jamais le slug tel quel.
- N'invente rien : uniquement ce que le titre et le corps fournis établissent."""


def repair_mojibake(text: str) -> str:
    """Repare le mojibake pour le texte envoye a l'IA (jamais l'index)."""
    for broken, fixed in _MOJIBAKE_TABLE:
        if broken in text:
            text = text.replace(broken, fixed)
    return text


def clean_body(body: str, max_chars: int = MAX_BODY_CHARS) -> str:
    """Corps nettoye pour le prompt : sans frontmatter, code ni tableaux."""
    text = body or ""
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.DOTALL)
    lines = [
        line for line in text.splitlines()
        if not line.lstrip().startswith("|")
    ]
    text = "\n".join(lines)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)          # images
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)      # liens -> texte
    text = re.sub(r"`[^`]*`", "", text)                       # code inline
    text = re.sub(r"<[^>]+>", " ", text)                      # HTML
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_chars:
        text = text[:max_chars].rsplit(" ", 1)[0].rstrip()
    return text


def build_prompt(title: str, body: str) -> dict[str, Any]:
    """Prompt versionne, temperature 0, entree titre + corps nettoye."""
    clean_title = repair_mojibake((title or "").strip())
    clean = repair_mojibake(clean_body(body))
    return {
        "prompt_version": PROMPT_VERSION,
        "temperature": 0,
        "system": _SYSTEM_PROMPT,
        "user": f"<titre>{clean_title}</titre>\n<corps>{clean}</corps>",
    }


_EN_STOP = frozenset(
    "the and for with that this from are was were has have will can its "
    "you your not but all one two use used using".split()
)
_FR_STOP = frozenset(
    "le la les des une est dans pour que qui sur avec plus pas par aux "
    "sont cette ces aux etre comme aussi mais nous vous ils elle".split()
)


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def language_hits(text: str) -> tuple[int, int]:
    """(hits EN, hits FR) sur mots-outils, accents replies."""
    words = re.findall(r"[a-z]+", _fold(text or ""))
    en = sum(1 for word in words if word in _EN_STOP)
    fr = sum(1 for word in words if word in _FR_STOP)
    return en, fr


def is_english_text(body: str) -> bool:
    """Langue du TEXTE de la fiche (pas du titre ni de la langue d'origine)."""
    en, fr = language_hits((body or "")[:4000])
    return en >= 10 and en >= 3 * max(fr, 1)


def load_holdout_exclusions(holdout_path: Path) -> set[str]:
    """expected_paths + acceptable_paths du holdout v4 fige : a ne pas etiqueter."""
    data = json.loads(Path(holdout_path).read_text(encoding="utf-8"))
    questions = data.get("questions", []) if isinstance(data, dict) else data
    excluded: set[str] = set()
    for question in questions:
        excluded.update(question.get("expected_paths") or [])
        excluded.update(question.get("acceptable_paths") or [])
    return excluded


def select_candidates(
    rows: list[dict[str, Any]],
    excluded_paths: set[str],
    *,
    exclude_holdout: bool = True,
) -> list[dict[str, Any]]:
    """Fiches a etiqueter : texte EN.

    exclude_holdout=True pour le pilote et tout reglage du prompt (ne jamais
    etiqueter les fiches du holdout v4 pendant les reglages). False au
    rollout : elles sont etiquetees comme les autres, meme prompt, sans
    traitement special, sinon la mesure finale ne mesure rien.
    """
    return [
        row for row in rows
        if (not exclude_holdout or row.get("path") not in excluded_paths)
        and is_english_text(str(row.get("body") or ""))
    ]


_GENERIC_TOKENS = frozenset({
    "ai", "tv", "url", "urls", "api", "sdk", "cli", "os", "id", "ip",
    "part", "step", "phase", "guide", "overview", "notes", "review",
    "llm", "cve", "gpu", "cpu",
    "am", "pm", "us", "usa", "u.s", "ceo", "ipo", "ia", "ci", "gb",
    "mb", "ram", "isp", "it", "ap", "moe", "wifi",
    "name", "address", "interface", "secondary", "gateway", "network",
    "open", "devicea", "readme.md",
    "ui-team", "data-center", "open-weight", "open-source",
})

# Noms de sources/medias dans les titres : jamais exiges dans les
# mots-cles (lots 010-011 sous les 90 % a cause d'eux).
_MEDIA_TOKENS = frozenset({
    "siliconangle", "techcrunch", "to5mac", "ghacks", "infohub",
    "github",
})

# Pluriels generiques ; les singuliers LLM/CVE/GPU/CPU sont generiques
# aussi (comme API/CLI), mais VLAN/IDE/SKU/UUID restent distinctifs.
_GENERIC_PLURALS = frozenset({
    "llms", "cves", "ais", "gpus", "cpus", "apis", "skus", "uuids",
    "ides", "vlans", "aps", "tpus",
})


def _is_hex_fragment(segment: str) -> bool:
    """Fragment hexadecimal type hash (a86d1f48, fbc0e6d), pas un produit."""
    return (
        len(segment) >= 6
        and re.fullmatch(r"[0-9a-fA-F]+", segment) is not None
        and any(ch.isdigit() for ch in segment)
        and any(ch.isalpha() for ch in segment)
    )


def _product_tokens(title: str, *, include_generic: bool = False) -> list[str]:
    """Noms distinctifs du titre : CamelCase, acronymes, versions.

    Exclut les slugs techniques (tirets multiples, hash), les codes de
    section (D14, E4.15.7), les acronymes generiques et leurs pluriels
    (AI, TV, URLs, LLMs, CVEs, AIs) et les fragments hexadecimaux type
    hash, seuls ou en suffixe (a86d1f48, fbc0e6d, search-860e772b) :
    les lots 001-005 rejetaient des etiquettes correctes pour ces formes.
    include_generic=True garde les acronymes generiques : presents dans
    les mots-cles, ils suffisent a valider (titre "... LLM ... CTO",
    mot-cle "observabilite LLM"), ils ne sont juste jamais exiges seuls.
    """
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9]*(?:[-.][A-Za-z0-9]+)*", title or "")
    distinctive = []
    for token in tokens:
        folded = _fold(token)
        if not include_generic and (
            folded in _GENERIC_TOKENS or folded in _MEDIA_TOKENS
        ):
            continue
        if not include_generic and folded in _GENERIC_PLURALS:
            continue  # pluriel generique : LLMs, CVEs, AIs, GPUs...
        if token.count("-") >= 2:
            continue  # slug technique, pas un nom de produit
        if _is_hex_fragment(re.split(r"[-.]", token)[-1]):
            continue  # fragment de hash, seul ou en suffixe de slug
        if re.fullmatch(r"[A-Z]\d+(\.\d+)*", token):
            continue  # code de section type D14 / E4.15.7
        if (
            any(ch.isdigit() for ch in token)
            or (len(token) >= 3 and token.isupper())
            or any(ch.isupper() for ch in token[1:])
        ):
            distinctive.append(token)
    return distinctive


def _sentence_count(summary: str) -> int:
    """Phrases reelles : versions, domaines et abreviations proteges."""
    text = summary or ""
    text = re.sub(r"(?<=\d)\.(?=\d)", "\x00", text)          # 7.4.1, 1.05
    text = re.sub(r"(?<=[A-Za-z])\.(?=[a-z]{2,}\b)", "\x00", text)  # Quay.io, kern.hz
    text = re.sub(
        r"\b(ex|etc|env|approx|fig|vol|no|art|cf|vs|dr|mme|mlle|st)\.",
        lambda m: m.group(1) + "\x00", text, flags=re.IGNORECASE,
    )
    return len([part for part in re.split(r"[.!?…]+", text) if part.strip()])


_PRIVATE_IP_RE = re.compile(
    r"\b(?:10(?:\.\d{1,3}){3}"
    r"|192\.168(?:\.\d{1,3}){2}"
    r"|172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2})\b"
)


def validate_label(label: Any, title: str) -> list[str]:
    """Erreurs de validation (liste vide = etiquette acceptee)."""
    errors: list[str] = []
    if not isinstance(label, dict):
        return ["etiquette: objet JSON attendu"]
    title_fr = label.get("title_fr")
    keywords = label.get("keywords_fr")
    summary = label.get("summary_fr")
    if not isinstance(title_fr, str) or not title_fr.strip():
        errors.append("title_fr: texte non vide attendu")
        title_fr = ""
    if not isinstance(keywords, list) or not all(
        isinstance(kw, str) and kw.strip() for kw in keywords
    ):
        errors.append("keywords_fr: liste de mots-cles attendue")
        keywords = []
    elif not 5 <= len(keywords) <= 10:
        errors.append(
            f"keywords_fr: 5 a 10 mots-cles attendus, {len(keywords)} recus"
        )
    if len({_fold(kw) for kw in keywords}) != len(keywords):
        errors.append("keywords_fr: doublons interdits")
    for keyword in keywords:
        if _fold(keyword.strip()) in VAGUE_KEYWORDS:
            errors.append(f"keywords_fr: mot-cle vague seul interdit: {keyword!r}")
    if not isinstance(summary, str) or not summary.strip():
        errors.append("summary_fr: texte non vide attendu")
        summary = ""
    else:
        sentences = _sentence_count(summary)
        if not 2 <= sentences <= 3:
            errors.append(
                f"summary_fr: 2 a 3 phrases attendues, {sentences} recues"
            )
        en, fr = language_hits(summary)
        if fr < 3 or fr <= en:
            errors.append("summary_fr: francais non detecte")
    # Aucune adresse IP privee dans l'etiquette (10/8, 192.168/16,
    # 172.16/12) : elle part dans l'index et les revues.
    label_text = " ".join([title_fr, *keywords, summary])
    if _PRIVATE_IP_RE.search(label_text):
        errors.append("etiquette: adresse IP privee interdite")
    tokens = _product_tokens(title)
    if tokens:
        keywords_folded = _fold(" ".join(keywords))
        acceptable = _product_tokens(title, include_generic=True)
        if not any(_fold(token) in keywords_folded for token in acceptable):
            errors.append(
                "keywords_fr: au moins 1 nom distinctif du titre attendu "
                f"dans les mots-cles ({', '.join(tokens[:5])})"
            )
    return errors


def generate_label(
    client: Callable[[dict[str, Any]], str],
    fiche: dict[str, Any],
    *,
    model: str,
) -> dict[str, Any]:
    """Genere et valide une etiquette via le client injecte (aucun reseau ici)."""
    prompt = build_prompt(str(fiche.get("title") or ""), str(fiche.get("body") or ""))
    raw = client(prompt)
    try:
        label = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"reponse IA non JSON strict: {exc}") from exc
    errors = validate_label(label, str(fiche.get("title") or ""))
    if errors:
        raise ValueError("etiquette invalide: " + "; ".join(errors))
    return {
        "path": fiche.get("path", ""),
        "source_sha256": fiche.get("sha256", ""),
        "title_fr": label["title_fr"].strip(),
        "keywords_fr": [kw.strip() for kw in label["keywords_fr"]],
        "summary_fr": label["summary_fr"].strip(),
        "model": model,
        "prompt_version": PROMPT_VERSION,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
