"""
Routeur intelligent ultra-performant — version optimisee.

Detection precise de l'intention, du domaine, de la complexite.
Outils minimum pour les requetes simples, maximum pour les complexes.
"""

import logging

from core.logging_setup import log_event
import os
import re

from core.circuit_breaker import circuit_breaker

logger = logging.getLogger("websearch-agent.router")

# ============================================================================
# NIVEAUX D'OUTILS — plus restrictif pour les requetes simples
# ============================================================================

TOOL_LEVELS: dict[int, list[str]] = {
    1: [
        "brave_search",
        "searxng_search",
        "research_search",
        "querit_search",
        "langsearch_search",
        "exa_search",
    ],
    2: [
        "searxng_search",
        "research_search",
        "tavily_search",
        "wikipedia_search",
        "wikipedia_en_search",
        "querit_search",
        "langsearch_search",
        "exa_search",
    ],
    3: [
        "searxng_search",
        "research_search",
        "tavily_search",
        "wikipedia_search",
        "wikipedia_en_search",
        "news_search",
        "datasets_search",
        "brave_search",
        "querit_search",
        "langsearch_search",
        "exa_search",
        "youcom_search",
        "parallel_search",
        "oxylabs_search",
    ],
}

# ============================================================================
# INDEX D'INTENT — patterns optimises, poids ajustes
# ============================================================================

INTENT_INDEX: dict[str, dict] = {
    "search_general": {
        "patterns": [
            r"\b(cherche|recherche|trouve|find|search|lookup|google)\b",
            r"\b(info|information|details?|detaille)\b",
        ],
        "weight": 0,
        "tools_boost": ["tavily_search"],
    },

    "explain": {
        "patterns": [
            r"\b(explique|expliquer|explain|comprendre|understand)\b",
            r"\b(comment (ça|cela|ca) (marche|fonctionne|works))\b",
        ],
        "weight": 15,
        "tools_boost": ["wikipedia_search", "wikipedia_en_search"],
    },

    "compare": {
        "patterns": [
            r"\b(compar|compare|comparison|vs|versus)\b",
            r"\b(diff[ée]rence|differ)\b",
            r"\b(quel est (le|la) meilleur|which is better)\b",
            r"\b(avantages?|inconv[ée]nients?|pros?|cons?)\b",
            r"\b(prefer|choisir entre|choose between)\b",
        ],
        "weight": 25,
        "tools_boost": ["tavily_search", "wikipedia_search"],
    },

    "news": {
        "patterns": [
            r"\b(actualit|actualité|news)\b",
            r"\b(dernier|dernière|recent|récent)\b",
            r"\b(aujourd'hui|hier|ce matin|cette semaine)\b",
            r"\b(breaking|actualit[ée]s?|sujet du jour|derni[èe]res?\s+nouvelles?)\b",
            r"\b(que se passe|what happening|what's new)\b",
        ],
        "weight": 20,
        "tools_boost": ["news_search"],
    },

    "code": {
        "patterns": [
            r"\b(github|repo|repository|code|coding|program)\b",
            r"\b(library|framework|package|sdk|npm|pip|cargo)\b",
            r"\b(installer|install|setup|configurer|configure)\b",
            r"\b(exemple|example|template|boilerplate)\b",
        ],
        "weight": 15,
        "tools_boost": [],
    },

    "data": {
        "patterns": [
            r"\b(dataset|data|donnees|données|open data)\b",
            r"\b(csv|json|excel|database|base de données)\b",
            r"\b(api|endpoint|streaming|temps r[ée]el|real-time)\b",
        ],
        "weight": 15,
        "tools_boost": ["datasets_search"],
    },

    "recommend": {
        "patterns": [
            r"\b(recommand|recommend|conseille|advise)\b",
            r"\b(meilleur|best|optimal|ideal|top)\b",
            r"\b(quoi utiliser|what to use|which tool)\b",
        ],
        "weight": 20,
        "tools_boost": ["tavily_search"],
    },

    "howto": {
        "patterns": [
            r"\b(comment|how to|how do I|how can I)\b",
            r"\b(tutoriel|tutorial|guide|step by step|étape)\b",
        ],
        "weight": 15,
        "tools_boost": ["tavily_search"],
    },

    "definition": {
        "patterns": [
            r"\b(d[ée]finition|definition|signification|meaning)\b",
            r"\b(concept|principe|principle|notion)\b",
            r"\b(qu'est-ce que|what is|what are)\b",
        ],
        "weight": 10,
        "tools_boost": ["wikipedia_search", "wikipedia_en_search"],
    },

    "history": {
        "patterns": [
            r"\b(histoire|history|origine|origin)\b",
            r"\b([ée]volution|evolution|developpement|development)\b",
            r"\b(depuis quand|since when|when was|quand)\b",
        ],
        "weight": 10,
        "tools_boost": ["wikipedia_search", "wikipedia_en_search"],
    },

    "technical": {
        "patterns": [
            r"\b(architecture|infrastructure|deploy|deployment)\b",
            r"\b(s[ée]curit[ée]|security|vuln[ée]rabilit[ée])\b",
            r"\b(performance|optimisation|scale|scalability)\b",
            r"\b(microservice|api|rest|graphql|grpc)\b",
        ],
        "weight": 20,
        "tools_boost": [],
    },

    "finance": {
        "patterns": [
            r"\b(finance|bourse|stock|crypto|bitcoin|ethereum)\b",
            r"\b(cours|price|market|march[ée]|trading)\b",
        ],
        "weight": 15,
        "tools_boost": ["news_search"],
    },

    "science": {
        "patterns": [
            r"\b(science|scientifique|scientific|research)\b",
            r"\b([ée]tude|study|paper|article|journal)\b",
            r"\b(exp[ée]riment|experiment|th[ée]orie|theory)\b",
        ],
        "weight": 15,
        "tools_boost": ["wikipedia_en_search"],
    },
}

# ============================================================================
# INDEX DE DOMAINES
# ============================================================================

DOMAIN_INDEX: dict[str, dict] = {
    "tech": {
        "keywords": [
            "python", "javascript", "typescript", "react", "vue", "angular",
            "node", "django", "fastapi", "flask", "rust", "golang", "java",
            "docker", "kubernetes", "aws", "gcp", "azure", "linux", "git",
            "github", "langchain", "ai", "ml", "llm", "gpt", "claude", "gemini", "openai",
            "html", "css", "sql", "nosql", "mongodb", "postgres",
            "redis", "kafka", "nginx", "apache", "webpack", "vite",
        ],
        "tools_boost": [],
    },
    "science": {
        "keywords": [
            "physique", "chimie", "biologie", "astronomie", "mathematiques",
            "physics", "chemistry", "biology", "astronomy",
            "quantum", "evolution", "genetique", "adn",
            "neuroscience", "ecologie", "climat",
        ],
        "tools_boost": ["wikipedia_search", "wikipedia_en_search"],
    },
    "history": {
        "keywords": [
            "histoire", "guerre", "revolution", "empire", "civilisation",
            "history", "war", "civilization",
            "medieval", "antiquite", "renaissance",
        ],
        "tools_boost": ["wikipedia_search", "wikipedia_en_search"],
    },
    "geography": {
        "keywords": [
            "pays", "ville", "continent", "ocean", "montagne", "fleuve",
            "country", "city", "mountain", "river",
            "carte", "geographie",
        ],
        "tools_boost": ["wikipedia_search"],
    },
    "philosophy": {
        "keywords": [
            "philosophie", "philosophy", "ethique", "ethics",
            "existence", "conscience", "pensee",
        ],
        "tools_boost": ["wikipedia_search", "wikipedia_en_search"],
    },
    "art": {
        "keywords": [
            "art", "peinture", "musique", "cinema",
            "litterature", "theatre", "danse", "sculpture",
        ],
        "tools_boost": ["wikipedia_search"],
    },
    "code": {
        "keywords": [
            "programmation", "algorithme", "variable", "fonction", "classe",
            "compil", "debug", "code", "developpeur", "ide", "editor",
            "bug", "refactor", "test", "unitaire", "module", "package",
        ],
        "tools_boost": ["searxng_search"],
    },
    "info": {
        "keywords": [
            "information", "c'est quoi", "definition", "definir",
            "expliquer", "fonctionner", "comment marche", "pourquoi",
            "principe", "concept", "notion", "signification",
        ],
        "tools_boost": ["wikipedia_search", "research_search"],
    },
    "actualite": {
        "keywords": [
            "actualite", "news", "breaking", "derniere",
            "dernier", "aujourd'hui", "hier", "ce matin", "ce soir",
            "recent", "nouveau", "nouvelle", "sujet du jour",
        ],
        "tools_boost": ["news_search", "searxng_search"],
    },
    "reseau": {
        "keywords": [
            "internet", "site web", "serveur", "dns", "cloud",
            "vpn", "firewall", "proxy", "ssl", "https",
            "reseau", "network", "bande passante", "latence",
        ],
        "tools_boost": ["searxng_search"],
    },
    "finance": {
        "keywords": [
            "bourse", "crypto", "bitcoin", "ethereum", "investissement",
            "trading", "action", "portefeuille", "dividende",
            "marche", "economie", "inflation", "taux", "interet",
        ],
        "tools_boost": ["news_search", "searxng_search", "research_search"],
    },
    "sante": {
        "keywords": [
            "medecine", "sante", "symptome", "traitement", "medicament",
            "maladie", "diagnostic", "docteur", "hopital", "pharmacie",
            "alimentation", "sport", "sommeil", "stress",
        ],
        "tools_boost": ["wikipedia_search", "research_search"],
    },
    "education": {
        "keywords": [
            "cours", "tutoriel", "formation", "apprendre", "etude",
            "ecole", "universite", "diplome", "examen", "exercice",
            "professeur", "eleve", "matiere", "programme",
        ],
        "tools_boost": ["searxng_search", "research_search"],
    },
    "sport": {
        "keywords": [
            "football", "basketball", "tennis", "match", "score",
            "championnat", "olympique", "joueur", "equipe", "entraineur",
            "coupe", "liga", "premier league", "nba", "atp",
        ],
        "tools_boost": ["news_search"],
    },
    "cuisine": {
        "keywords": [
            "recette", "cuisson", "ingredient", "plat",
            "four", "cuisine", "mijoter", "griller",
            "dessert", "entree", "menu", "chef",
        ],
        "tools_boost": ["searxng_search"],
    },
    "mode": {
        "keywords": [
            "vetement", "tendance", "style", "fashion",
            "luxe", "couture", "marque", "collection", "accessoire",
            "chaussure", "montre", "bijou", "sac",
        ],
        "tools_boost": ["searxng_search"],
    },
    "musique": {
        "keywords": [
            "chanson", "album", "concert", "artiste", "playlist",
            "guitare", "piano", "batterie", "melodie", "rythme",
            "rap", "rock", "jazz", "classique", "electro",
        ],
        "tools_boost": ["searxng_search"],
    },
    "cinema": {
        "keywords": [
            "film", "serie", "acteur", "actrice", "realisateur",
            "netflix", "critique", "bande-annonce", "oscar",
            "comedie", "drame", "thriller", "horreur", "documentaire",
        ],
        "tools_boost": ["searxng_search", "wikipedia_search"],
    },
    "jeu_video": {
        "keywords": [
            "jeu", "ps5", "xbox", "nintendo", "steam",
            "rpg", "fps", "mmo", "gaming", "console",
            "joueur", "partie", "niveau", "boss",
        ],
        "tools_boost": ["searxng_search"],
    },
    "voyage": {
        "keywords": [
            "hotel", "vol", "touristique",
            "visa", "bagage", "reservation", "croisiere",
            "plage", "camping", "road trip",
        ],
        "tools_boost": ["searxng_search", "wikipedia_search"],
    },
    "immobilier": {
        "keywords": [
            "appartement", "maison", "loyer", "achat", "terrain",
            "copropriete", "notaire", "hypothèque", "investissement locatif",
            "surface", "chambre", "salon", "jardin",
        ],
        "tools_boost": ["searxng_search", "research_search"],
    },
    "automobile": {
        "keywords": [
            "voiture", "vehicule", "essence", "electrique",
            "permis", "entretien", "pneu", "moteur", "cote",
            "marque", "conso", "garage",
        ],
        "tools_boost": ["searxng_search"],
    },
    "juridique": {
        "keywords": [
            "loi", "droit", "contrat", "avocat", "tribunal",
            "juridique", "justice", "reglement", "norme",
            "procedure", "litige", "contentieux", "amende",
        ],
        "tools_boost": ["research_search", "wikipedia_search"],
    },
    "animaux": {
        "keywords": [
            "chien", "chat", "animal", "veterinaire",
            "race", "nourriture",
            "poisson", "oiseau", "hamster", "cheval",
        ],
        "tools_boost": ["searxng_search"],
    },
    "jardinage": {
        "keywords": [
            "plante", "jardin", "fleur", "arrosage", "terre",
            "potager", "taille", "semis", "recolte", "compost",
            "arbuste", "gazon", "roseraie", "serre",
        ],
        "tools_boost": ["searxng_search"],
    },
    "maison": {
        "keywords": [
            "decoration", "bricolage", "renovation", "meuble", "design",
            "peinture", "carrelage", "plomberie", "electricite",
            "salle de bain", "salon", "chambre",
        ],
        "tools_boost": ["searxng_search"],
    },
}

# ============================================================================
# REGEX PRE-COMPILES — detection ultra-rapide des domaines
# ============================================================================

_DOMAIN_PATTERNS: dict[str, re.Pattern] = {}
for _name, _data in DOMAIN_INDEX.items():
    _pattern = "|".join(re.escape(kw) for kw in _data["keywords"])
    _DOMAIN_PATTERNS[_name] = re.compile(r"\b(" + _pattern + r")\b", re.IGNORECASE)


# ============================================================================
# CHARGEMENT DOMAINES CUSTOM — data/custom_domains.json
# ============================================================================

def _load_custom_domains() -> dict[str, dict]:
    """Charge les domaines custom depuis data/custom_domains.json."""
    try:
        import json
        import os
        path = os.path.join(os.path.dirname(__file__), '..', 'data', 'custom_domains.json')
        if os.path.exists(path):
            with open(path) as f:
                custom = json.load(f)
            for name, data in custom.items():
                DOMAIN_INDEX[name] = data
                pattern = "|".join(re.escape(kw) for kw in data.get("keywords", []))
                _DOMAIN_PATTERNS[name] = re.compile(r"\b(" + pattern + r")\b", re.IGNORECASE)
            logger.info("Loaded %d custom domains from custom_domains.json", len(custom))
            return custom
    except Exception as e:
        logger.warning("Failed to load custom domains: %s", e)
    return {}


# Charger au démarrage
CUSTOM_DOMAINS = _load_custom_domains()

# ============================================================================
# SIGNAUX DE COMPLEXITE — calibres pour un scoring precis
# ============================================================================

COMPLEXITY_SIGNALS: dict[str, list[tuple[str, int]]] = {
    "structure": [
        (r"^(pourquoi|comment) ", 15),
        (r"^(quel|quelle|quels|quelles) ", 5),
        (r"^(est-ce que|is it) ", 5),
        (r"\?$", 2),
    ],
    "length": [
        (r"^.{1,15}$", -15),
        (r"^.{16,30}$", -5),
        (r"^.{31,60}$", 5),
        (r"^.{61,}$", 15),
    ],
    "connectors": [
        (r"\b(et|and)\b", 2),
        (r"\b(mais|but|however)\b", 5),
        (r"\b(donc|so|therefore)\b", 5),
        (r"\b(bien que|although)\b", 8),
    ],
    "cognitive": [
        (r"\b(analyser|analyse|analyze)\b", 15),
        (r"\b(evaluer|evaluate)\b", 15),
        (r"\b(comparer|compare|comparison)\b", 20),
        (r"\b(synthetiser|synthetize)\b", 15),
        (r"\b(debattre|debate)\b", 15),
    ],
    "temporal": [
        (r"\b(aujourd'hui|today|maintenant)\b", 5),
        (r"\b(en 20\d{2}|in 20\d{2})\b", 8),
        (r"\b(depuis|since|pendant|during)\b", 5),
    ],
    "quantification": [
        (r"\b(combien|how much|how many)\b", 10),
        (r"\b(statistique|statistics|stats)\b", 10),
        (r"\b(pourcentage|percent|%)\b", 5),
    ],
}

# Pre-compiled patterns for performance
_COMPILED_COMPLEXITY: dict[str, list[tuple[re.Pattern, int]]] = {
    cat: [(re.compile(p), w) for p, w in signals]
    for cat, signals in COMPLEXITY_SIGNALS.items()
}

SIMPLIFICATION_SIGNALS: list[tuple[str, int]] = [
    (r"^[a-z]{1,15}$", -20),
    (r"^[a-z]+ [a-z]{1,10}$", -10),
    (r"^(qui a|who is|qui est)\b", -10),
    (r"^(combien|quel age)\b", -5),
    (r"^(ou se trouve|where is)\b", -10),
]

_COMPILED_SIMPLIFICATION: list[tuple[re.Pattern, int]] = [
    (re.compile(p), w) for p, w in SIMPLIFICATION_SIGNALS
]

# ============================================================================
# INDEX DE MOTS-CLES PAR OUTIL — scoring differentiel
# ============================================================================

TOOL_KEYWORD_INDEX: dict[str, dict] = {
    "news_search": {
        "primary": ["actualit", "news", "breaking", "headline"],
        "secondary": ["dernier", "récent", "aujourd'hui", "hier", "sujet du jour", "flash"],
        "boost": 25,
    },
    "datasets_search": {
        "primary": ["dataset", "data", "donnees", "open data"],
        "secondary": ["csv", "json", "excel", "database", "api", "streaming", "climat", "economie"],
        "boost": 20,
    },
    "wikipedia_search": {
        "primary": ["définition", "definition", "concept", "principe", "histoire"],
        "secondary": ["biographie", "qui est", "théorie", "encyclopédie", "origine"],
        "boost": 15,
    },
    "wikipedia_en_search": {
        "primary": ["technical", "scientific", "research", "specification"],
        "secondary": ["academic", "journal", "methodology", "thesis", "algorithm"],
        "boost": 15,
    },
    "tavily_search": {
        "primary": ["recherche", "search", "information", "comparatif", "comparaison"],
        "secondary": ["récent", "source", "article", "meilleur", "avis", "review"],
        "boost": 10,
    },
    "brave_search": {
        "primary": ["recherche", "search", "information", "privé", "private"],
        "secondary": ["web", "internet", "rapide", "sans tracking", "sécurisé"],
        "boost": 10,
    },
    "searxng_search": {
        "primary": ["recherche", "search", "trouver", "chercher", "info"],
        "secondary": ["métamoteur", "meta search", "open source", "multi-source", "privacy"],
        "boost": 15,
    },
    "research_search": {
        "primary": ["recherche approfondie", "deep research", "analyse", "comparatif", "comparaison"],
        "secondary": ["académique", "scientifique", "encyclopédique", "étude", "étude de cas"],
        "boost": 15,
    },
    "exa_search": {
        "primary": ["recherche", "search", "sémantique", "semantic", "intelligent"],
        "secondary": ["web", "internet", "contenu", "articles", "documents"],
        "boost": 10,
    },
}


def _compute_complexity(query: str) -> int:
    """Score de complexite optimise (0-100)."""
    score = 25
    q = query.lower().strip()

    for category, signals in _COMPILED_COMPLEXITY.items():
        for pattern, weight in signals:
            if pattern.search(q):
                score += weight

    for pattern, weight in _COMPILED_SIMPLIFICATION:
        if pattern.search(q):
            score += weight

    for intent_data in INTENT_INDEX.values():
        for pattern in intent_data["patterns"]:
            if re.search(pattern, q):
                score += intent_data["weight"]
                break

    domain_count = sum(
        1 for name, pat in _DOMAIN_PATTERNS.items()
        if pat.search(q)
    )
    if domain_count > 1:
        score += domain_count * 5

    return max(0, min(100, score))


def _detect_intent(query: str) -> list[str]:
    q = query.lower()
    intents = []
    for name, data in INTENT_INDEX.items():
        for pattern in data["patterns"]:
            if re.search(pattern, q):
                intents.append(name)
                break
    return intents


def _detect_domain(query: str) -> list[str]:
    """Détecte les domaines d'une requête using pre-compiled regex (ultra-rapide)."""
    return [name for name, pat in _DOMAIN_PATTERNS.items() if pat.search(query)]


# ============================================================================
# SIGNAUX DE FRAICHEUR — pour les requêtes événementielles récentes
# ============================================================================

_FRESHNESS_SIGNALS: list[tuple[re.Pattern, str]] = [
    # Année récente + événement
    (r"\b(20\d{2})\b.*\b(coupe|championnat|élection|election|oscar|oscars|nobel|grammy|olympique|olympic|finale|gagnant|winner|vainqueur)\b", "event_year"),
    (r"\b(coupe|championnat|élection|election|oscar|oscars|nobel|grammy|olympique|olympic|finale|gagnant|winner|vainqueur)\b.*\b(20\d{2})\b", "event_year"),
    # "qui a gagné" style
    (r"\b(qui[a-z\s]*a?\s*gagn[ée]r|who won|which team won|quel est le gagnant)\b", "who_won"),
    # Dernière actualité
    (r"\b(derni[eè]re?s?\s+(nouvelle|r[ée]sultat|score|info|break|update)|latest |most recent )", "latest"),
    # Score / match
    (r"\b(score|r[és]ultat)\s+(du|de|d')\s+(match|jeu|partie)\b", "score"),
    # Breaking / aujourd'hui
    (r"\b(breaking|flash info|urgence|breaking news|live update|en direct)\b", "breaking"),
    # Qui est le/la actuel(le) / champion
    (r"\b(qui ?est ?le ?(actuel|champion|leader|roi)|who is the current)\b", "current_leader"),
]

_COMPILED_FRESHNESS: list[tuple[re.Pattern, str]] = [
    (re.compile(p), label) for p, label in _FRESHNESS_SIGNALS
]

# Sources prioritaires pour les requêtes fraîches
_FRESH_SOURCES: list[str] = [
    "searxng_search",
    "news_search",
]


def _detect_temporal_query(query: str) -> list[str]:
    """Détecte si une requête nécessite des résultats frais/temps réel.
    Retourne la liste des signaux temporels détectés."""
    q = query.lower()
    signals = []
    for pattern, label in _COMPILED_FRESHNESS:
        if pattern.search(q):
            signals.append(label)
    return signals


def _boost_fresh_sources(tools: list[str]) -> list[str]:
    """Décale les sources temps-réel en tête de liste pour les requêtes fraîches.
    Préserve l'ordre relatif des autres outils."""
    boosted = []
    inserted = False
    for tool in tools:
        if not inserted and tool in _FRESH_SOURCES:
            # Insérer les sources fraîches en premier
            for fs in _FRESH_SOURCES:
                if fs in tools and fs not in boosted:
                    boosted.append(fs)
            inserted = True
    if inserted:
        # Ajouter les outils non-fraîches dans l'ordre original
        for t in tools:
            if t not in _FRESH_SOURCES and t not in boosted:
                boosted.append(t)
        return boosted
    return tools


# ============================================================================
# MODULE-BASED SOURCE BOOSTS — sources privilegiees par module metier
# ============================================================================

MODULE_SOURCE_BOOSTS: dict[str, list[str]] = {
    "productivity": ["searxng_search"],
    "design": ["research_search"],
    "marketing": ["news_search", "searxng_search", "tavily_search"],
    "engineering": ["searxng_search"],
    "data": ["datasets_search"],
    "finance": ["news_search", "tavily_search"],
    "product_management": ["tavily_search", "research_search"],
    "pdf_viewer": ["searxng_search"],
    "sales": ["tavily_search", "news_search"],
    "operations": ["searxng_search", "research_search"],
    "legal": ["research_search", "wikipedia_search"],
    "enterprise_search": ["searxng_search", "tavily_search"],
    "small_business": ["news_search", "tavily_search"],
    "human_resources": ["news_search", "research_search"],
    "customer_support": ["searxng_search", "research_search"],
    "bio_research": ["research_search", "wikipedia_search", "wikipedia_en_search"],
}


def _get_module_boosted_tools() -> list[str]:
    """Retourne les outils boostes par les modules actifs."""
    try:
        from core.settings import _get_setting
        enabled = _get_setting("plugins", "enabled_modules", [])
        boosted = []
        for mod in enabled:
            if mod in MODULE_SOURCE_BOOSTS:
                for tool in MODULE_SOURCE_BOOSTS[mod]:
                    if tool not in boosted:
                        boosted.append(tool)
        return boosted
    except Exception:
        logger.warning("exception non bloquante ignoree", exc_info=True, extra={"event": "exception.suppressed", "fields": {"location": "sources/router.py:772"}})
        return []


def _detect_specific_tools(query: str) -> list[str]:
    q = query.lower()
    scores = {}

    for tool, idx in TOOL_KEYWORD_INDEX.items():
        s = 0
        for kw in idx["primary"]:
            if kw in q:
                s += idx["boost"] * 2
        for kw in idx["secondary"]:
            if kw in q:
                s += idx["boost"]
        if s > 0:
            scores[tool] = s

    return [t for t, _ in sorted(scores.items(), key=lambda x: x[1], reverse=True)]


def _get_boosted_tools(intents: list[str], domains: list[str]) -> list[str]:
    boosted = []
    for intent in intents:
        for tool in INTENT_INDEX.get(intent, {}).get("tools_boost", []):
            if tool not in boosted:
                boosted.append(tool)
    for domain in domains:
        for tool in DOMAIN_INDEX.get(domain, {}).get("tools_boost", []):
            if tool not in boosted:
                boosted.append(tool)
    return boosted


# ============================================================================
# MoE (MIXTURE OF EXPERTS) — scoring dynamique par source
# ============================================================================

# Mapping tool -> type de source (pour la diversité)
_SOURCE_TYPE_MAP: dict[str, str] = {
    "searxng_search": "web",
    "tavily_search": "web",
    "brave_search": "web",
    "querit_search": "web",
    "langsearch_search": "web",
    "exa_search": "web",
    "research_search": "research",
    "wikipedia_search": "encyclopedie",
    "wikipedia_en_search": "encyclopedie",
    "news_search": "news",
    "datasets_search": "data",
}


def _get_source_type(tool: str) -> str:
    """Retourne le type d'une source (web, research, code, news, etc.)."""
    return _SOURCE_TYPE_MAP.get(tool, "web")


# Intentions a source canonique : si elle est utilisable, on la prend
# (pas de tirage). Sinon, tirage dans le groupe.
_CANONICAL = {"news": "news_search", "definition": "wikipedia_search"}


def route_query(query: str, pick_tool: bool = True) -> dict:
    """Choisit UNE source : groupe actif + tirage aleatoire.

    pick_tool=False : resout le groupe sans tirer (pas de consommation
    de la rotation, pour un usage pre-cache).
    """
    from sources import groups

    score = _compute_complexity(query)
    level = 1 if score < 40 else 2 if score < 65 else 3
    intents = _detect_intent(query)

    if "data" in intents and groups.members("data"):
        group = "data"
    elif {"definition", "news"} & set(intents) and groups.members("autre"):
        group = "autre"
    else:
        group = groups.active_group()

    tool = None
    if pick_tool:
        for intent in intents:
            cand = _CANONICAL.get(intent)
            if cand and cand in groups.members(group):
                tool = cand
                break
        if tool is None:
            tool = groups.pick(group)
    logger.info(
        "Route: score=%d, level=%d, intents=%s, group=%s, tool=%s",
        score, level, intents, group, tool,
    )
    log_event(
        logger, "router.decision", level=logging.DEBUG, msg="decision de routage",
        level_num=level, intents=intents, group=group, tool=tool,
    )
    return {
        "tools": [tool] if tool else [],
        "level": level,
        "group": group,
        "complexity_score": score,
    }

# Mapping source -> variable d'env requise (None = pas de cle requise)
_SOURCE_API_KEYS: dict[str, str | None] = {
    "brave_search": "BRAVE_API_KEY",
    "tavily_search": "TAVILY_API_KEY",
    "querit_search": "QUERIT_API_KEY",
    "langsearch_search": "LANGSEARCH_API_KEY",
    "exa_search": "EXA_API_KEY",
    "youcom_search": "YOUCOM_API_KEY",
    "parallel_search": "PARALLEL_API_KEY",
    "oxylabs_search": "OXYLABS_API_KEY",
}


# ============================================================================
# SOURCES DESACTIVEES — variable d'env DISABLED_SOURCES (separee par virgules)
# Exclut des sources du pipeline sans supprimer leur connecteur.
# (Mecanisme deja expose par l'admin /admin/sources, ici rendu effectif.)
# ============================================================================

def _disabled_source_names() -> set[str]:
    """Noms des sources desactivees.

    Deux sources de verite, unies : `DISABLED_SOURCES` (env de deploiement) et
    `plugins.disabled_sources` (reglage admin, modifiable a chaud).
    """
    raw = os.getenv("DISABLED_SOURCES", "") or ""
    names = {s.strip() for s in raw.split(",") if s.strip()}
    try:
        from core.settings import _get_setting

        names.update(str(s).strip() for s in _get_setting("plugins", "disabled_sources", []) if str(s).strip())
    except Exception as exc:  # settings illisibles : on garde l'env
        logger.debug("sources desactivees: settings illisibles (%s)", exc)
    return names


def _is_tool_disabled(tool: str) -> bool:
    """Verifie si un outil (ex: wikipedia_search) est desactive."""
    name = tool[:-7] if tool.endswith("_search") else tool
    return name in _disabled_source_names()


def _has_valid_key(source: str) -> bool:
    """Verifie si une source a une cle API valide (env puis settings.json)."""
    from core.secrets import has_secret

    env_var = _SOURCE_API_KEYS.get(source)
    if env_var is None:
        return True  # Pas de cle requise
    return has_secret(env_var)



if __name__ == "__main__":
    queries = [
        "python",
        "qu'est-ce que le W3C",
        "comparaison entre React et Vue.js pour un projet SPA",
        "quel est le meilleur framework AI en 2026 et pourquoi",
        "github langchain",
        "actualites IA",
        "dataset climat",
        "difference entre SQL et NoSQL",
        "comment installer Docker sur Ubuntu",
        "histoire de la philosophie grecque",
        "recherche sur la securite des APIs REST",
        "bonjour",
    ]

    for q in queries:
        r = route_query(q)
        print(f"\n{'='*60}")
        print(f"Query: {q}")
        print(f"  Score: {r['complexity_score']}, Niveau: {r['level']}")
        print(f"  Intentions: {r['intents']}")
        print(f"  Domaines: {r['domains']}")
        print(f"  Tools ({len(r['tools'])}): {r['tools']}")
