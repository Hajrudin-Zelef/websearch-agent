"""
Tests unitaires pour sources/router.py.

Basé sur les 11 requêtes du bloc `if __name__ == "__main__":` de router.py,
plus un test structurel vérifiant que toute source dans SOURCES apparaît
dans au moins un niveau de TOOL_LEVELS.
"""

import os
import sys
import unittest

# Ajouter le répertoire parent au path pour importer les sources
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sources import SOURCES
from sources.registry import REGISTRY
from sources.router import (
    _FRESH_SOURCES,
    TOOL_LEVELS,
    _boost_fresh_sources,
    _detect_temporal_query,
    route_query,
)


class TestRouterQueries(unittest.TestCase):
    """Tests des requetes de demonstration (contrat : 1 outil, groupe)."""

    def check(self, query, level=None, group=None):
        r = route_query(query)
        self.assertEqual(len(r["tools"]), 1, "1 seul outil attendu pour %r" % query)
        self.assertIn(r["tools"][0], REGISTRY, "outil inconnu route: %s" % r["tools"][0])
        if level is not None:
            self.assertEqual(r["level"], level, query)
        if group is not None:
            self.assertEqual(r["group"], group, query)
        return r

    def test_python(self):
        self.check("python", level=1, group="gratuit")

    def test_w3c_definition(self):
        self.check("qu'est-ce que le W3C", level=1, group="autre")

    def test_comparaison_react_vue(self):
        r = self.check("comparaison entre React et Vue.js pour un projet SPA")
        self.assertGreater(r["complexity_score"], 25)

    def test_meilleur_framework_ai(self):
        self.check("quel est le meilleur framework AI en 2026 et pourquoi", level=3, group="gratuit")

    def test_github_langchain(self):
        self.check("github langchain", level=1, group="gratuit")

    def test_actualites_ia(self):
        self.check("actualites IA", level=1, group="autre")

    def test_dataset_climat(self):
        r = self.check("dataset climat", level=1, group="data")
        self.assertEqual(r["tools"], ["datasets_search"])

    def test_sql_vs_nosql(self):
        self.check("difference entre SQL et NoSQL", level=2, group="gratuit")

    def test_installer_docker(self):
        self.check("comment installer Docker sur Ubuntu", level=3, group="gratuit")

    def test_histoire_philosophie(self):
        self.check("histoire de la philosophie grecque", level=2, group="gratuit")

    def test_securite_apis(self):
        self.check("recherche sur la securite des APIs REST", level=2, group="gratuit")

    def test_bonjour(self):
        r = self.check("bonjour", level=1, group="gratuit")
        self.assertEqual(r["complexity_score"], 0)


class TestSingleToolRouting(unittest.TestCase):
    """Un seul outil par requete, groupe attendu."""

    def test_python_un_seul_outil_groupe_gratuit(self):
        r = route_query("python")
        self.assertEqual(len(r["tools"]), 1)
        self.assertEqual(r["group"], "gratuit")

    def test_dataset_groupe_data(self):
        self.assertEqual(route_query("dataset climat")["group"], "data")

    def test_actualites_groupe_autre(self):
        self.assertEqual(route_query("actualites IA")["group"], "autre")

    def test_news_canonique_si_utilisable(self):
        r = route_query("actualites IA")
        self.assertEqual(r["tools"], ["news_search"])

    def test_definition_canonique_si_utilisable(self):
        r = route_query("qu'est-ce que le W3C")
        self.assertEqual(r["tools"], ["wikipedia_search"])

    def test_pick_differe_ne_tire_pas(self):
        r = route_query("python", pick_tool=False)
        self.assertEqual(r["tools"], [])
        self.assertEqual(r["group"], "gratuit")


class TestStructuralCoverage(unittest.TestCase):
    """Test structurel : toute source doit apparaître dans au moins un niveau."""

    def test_all_sources_in_tool_levels(self):
        """Vérifie que chaque source non-optionnelle de SOURCES a un tool dans TOOL_LEVELS."""
        # Construire la map source -> tool_name attendu
        source_to_tool = {}
        for name, meta in SOURCES.items():
            if meta.get("optional"):
                continue
            if name == "datasets":
                source_to_tool[name] = "datasets_search"
            else:
                source_to_tool[name] = f"{name}_search"

        # Collecter tous les tools de TOOL_LEVELS
        all_level_tools = set()
        for tools in TOOL_LEVELS.values():
            all_level_tools.update(tools)

        # Vérifier chaque source
        missing = []
        for source_name, tool_name in source_to_tool.items():
            if tool_name not in all_level_tools:
                missing.append(f"{source_name} -> {tool_name}")

        self.assertEqual(
            missing, [],
            f"Sources absentes de TOOL_LEVELS : {missing}"
        )

    def test_levels_are_non_empty(self):
        """Chaque niveau de TOOL_LEVELS contient au moins un outil."""
        for level, tools in TOOL_LEVELS.items():
            self.assertGreater(len(tools), 0, f"Niveau {level} est vide")

    def test_level1_smaller_than_level3(self):
        """Le niveau 1 a moins d'outils que le niveau 3."""
        self.assertLess(
            len(TOOL_LEVELS[1]),
            len(TOOL_LEVELS[3]),
            "Le niveau 1 devrait avoir moins d'outils que le niveau 3"
        )


class TestTemporalFreshness(unittest.TestCase):
    """Tests pour la détection temporelle et le boost de fraîcheur."""

    def test_detect_temporal_event_year(self):
        """Détecte 'coupe du monde 2026' comme requête temporelle."""
        signals = _detect_temporal_query("qui a gagner la coupe du monde 2026")
        self.assertIn("event_year", signals)

    def test_detect_temporal_who_won(self):
        """Détecte 'qui a gagné' comme signal temporel."""
        signals = _detect_temporal_query("qui a gagné l'election 2024")
        self.assertIn("event_year", signals)  # année + événement

    def test_detect_temporal_latest(self):
        """Détecte 'dernière nouvelle' comme signal temporel."""
        signals = _detect_temporal_query("dernière nouvelle sur le climat")
        self.assertIn("latest", signals)

    def test_detect_temporal_brief_news(self):
        """Détecte 'breaking news' comme signal temporel."""
        signals = _detect_temporal_query("breaking news tech")
        self.assertIn("breaking", signals)

    def test_detect_temporal_current_leader(self):
        """Détecte 'champion actuel' comme signal temporel."""
        signals = _detect_temporal_query("qui est le champion actuel du monde")
        self.assertIn("current_leader", signals)

    def test_detect_non_temporal_history(self):
        """Une requête historique ne déclenche pas les signaux temporels."""
        signals = _detect_temporal_query("histoire de la philosophie grecque")
        self.assertEqual(signals, [])

    def test_detect_non_tempal_generic_question(self):
        """Une question générique ne déclenche pas les signaux temporels."""
        signals = _detect_temporal_query("comment fonctionne un moteur de recherche")
        self.assertEqual(signals, [])

    def test_boost_fresh_sources_order(self):
        """Les fresh sources sont déplacées en tête de liste."""
        tools = [
            "tavily_search", "wikipedia_search", "searxng_search",
            "research_search", "news_search", "youtube_search",
        ]
        boosted = _boost_fresh_sources(tools)
        
        # Vérifier qu'aucune source non-fraîche n'apparaît AVANT une source fraîche
        seen_fresh = False
        non_fresh_before_fresh = []
        for t in boosted:
            if t in _FRESH_SOURCES:
                seen_fresh = True
            elif not seen_fresh:
                non_fresh_before_fresh.append(t)
        
        self.assertEqual(
            non_fresh_before_fresh, [],
            f"Sources non-fraîches détectées avant les sources fraîches: {non_fresh_before_fresh}"
        )

    def test_route_temporal_prioritizes_fresh(self):
        """Une requete temporelle est routee comme les autres : 1 outil valide."""
        r = route_query("qui a gagner la coupe du monde 2026")
        self.assertEqual(len(r["tools"]), 1)
        self.assertIn(r["tools"][0], REGISTRY)


    def test_route_non_temporal_unchanged(self):
        """Une requete non-temporelle est routee sans erreur, outils valides."""
        r_normal = route_query("histoire de la philosophie grecque")
        self.assertEqual(len(r_normal["tools"]), 1)
        self.assertIn(r_normal["tools"][0], REGISTRY)


if __name__ == "__main__":
    unittest.main()
