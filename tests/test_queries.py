"""
Unit tests for the U3 QueryEngine module.
Verifies all 10 required queries, alias resolution, and edge-case handling.
"""

import unittest

from src.queries import QueryEngine


def _build_test_graphs(academicians):
    """Build lightweight adjacency dictionaries for QueryEngine tests."""
    bipartite = {}
    similarity = {}
    field_graph = {}
    uni_field = {}

    def add_edge(g, u, v, w=1.0, inc=False):
        g.setdefault(u, {})
        g.setdefault(v, {})
        if inc:
            g[u][v] = g[u].get(v, 0.0) + w
            g[v][u] = g[v].get(u, 0.0) + w
        else:
            g[u][v] = w
            g[v][u] = w

    for acad in academicians:
        name = acad["name"]
        uni = acad["university"]
        fields = sorted(set(acad["fields"]))
        similarity.setdefault(name, {})

        for f in fields:
            add_edge(bipartite, name, f, 1.0)
            add_edge(uni_field, uni, f, 1.0, inc=True)

        for i in range(len(fields)):
            for j in range(i + 1, len(fields)):
                add_edge(field_graph, fields[i], fields[j], 1.0, inc=True)

    for i in range(len(academicians)):
        for j in range(i + 1, len(academicians)):
            f1 = set(academicians[i]["fields"])
            f2 = set(academicians[j]["fields"])
            sim = len(f1 & f2) / len(f1 | f2)
            if sim > 0:
                add_edge(similarity, academicians[i]["name"], academicians[j]["name"], sim)

    return bipartite, similarity, field_graph, uni_field


class TestQueryEngine(unittest.TestCase):
    """Test suite covering all 10 mandatory queries in QueryEngine."""

    def setUp(self):
        self.sample_academicians = [
            {
                "id": "acad_0001",
                "name": "Ahmet Yilmaz",
                "title": "Prof. Dr.",
                "university": "Bursa Technical University",
                "department": "Computer Engineering",
                "fields": ["Machine Learning", "Computer Vision", "Deep Learning"],
            },
            {
                "id": "acad_0002",
                "name": "Elif Kaya",
                "title": "Assoc. Prof. Dr.",
                "university": "Middle East Technical University",
                "department": "Computer Engineering",
                "fields": ["Machine Learning", "Natural Language Processing"],
            },
            {
                "id": "acad_0003",
                "name": "John Smith",
                "title": "Professor",
                "university": "Massachusetts Institute of Technology",
                "department": "Computer Science",
                "fields": ["Natural Language Processing", "Robotics"],
            },
            {
                "id": "acad_0004",
                "name": "Can Demir",
                "title": "Asst. Prof. Dr.",
                "university": "Istanbul Technical University",
                "department": "Computer Engineering",
                "fields": ["Cybersecurity", "Computer Networks"],
            },
        ]
        aliases = {
            "btu": "Bursa Technical University",
            "bursa technical university": "Bursa Technical University",
            "metu": "Middle East Technical University",
            "middle east technical university": "Middle East Technical University",
            "mit": "Massachusetts Institute of Technology",
            "massachusetts institute of technology": "Massachusetts Institute of Technology",
            "itu": "Istanbul Technical University",
            "istanbul technical university": "Istanbul Technical University",
        }
        g_bip, g_sim, g_fld, g_uni = _build_test_graphs(self.sample_academicians)
        self.engine = QueryEngine(
            self.sample_academicians,
            g_bip,
            g_sim,
            g_fld,
            g_uni,
            university_aliases=aliases,
        )

    def test_query_1_basic_lookups(self):
        ml_acads = self.engine.list_by_field("machine learning")
        self.assertEqual(len(ml_acads), 2)

        profile = self.engine.list_fields_of_academician("Ahmet Yilmaz")
        self.assertIsNotNone(profile)
        self.assertIn("Deep Learning", profile["fields"])

        btu_acads = self.engine.list_by_university("BTU")
        self.assertEqual(len(btu_acads), 1)
        self.assertEqual(btu_acads[0]["name"], "Ahmet Yilmaz")

    def test_query_2_shortest_path_bfs(self):
        path = self.engine.shortest_path_bfs("Ahmet Yilmaz", "John Smith")
        self.assertEqual(
            path,
            [
                "Ahmet Yilmaz",
                "Machine Learning",
                "Elif Kaya",
                "Natural Language Processing",
                "John Smith",
            ],
        )
        unreachable = self.engine.shortest_path_bfs("Ahmet Yilmaz", "Can Demir")
        self.assertEqual(unreachable, [])
        self.assertIsNone(self.engine.shortest_path_bfs("Unknown Person", "Ahmet Yilmaz"))

    def test_query_3_central_nodes(self):
        central = self.engine.top_central_nodes(top_n=2)
        self.assertEqual(central["top_academicians"][0]["name"], "Ahmet Yilmaz")
        self.assertEqual(central["top_academicians"][0]["degree"], 3)

    def test_query_4_connected_components(self):
        comp = self.engine.connected_components_summary()
        self.assertEqual(comp["component_count"], 2)
        self.assertEqual(comp["largest_component_size"], 3)
        self.assertFalse(comp["is_fully_connected"])

    def test_query_5_similar_academicians(self):
        similar = self.engine.top_similar_academicians("Elif Kaya", top_n=5)
        self.assertEqual(len(similar), 2)
        self.assertAlmostEqual(similar[0]["similarity"], 1 / 3, places=4)

    def test_query_6_top_fields_per_university(self):
        uni_tops = self.engine.top_fields_per_university(top_n=5)
        self.assertIn("Bursa Technical University", uni_tops)
        self.assertEqual(len(uni_tops["Bursa Technical University"]), 3)

    def test_query_7_and_8_similarities(self):
        sim_unis = self.engine.most_similar_universities(top_n=5)
        self.assertTrue(len(sim_unis) >= 1)

        collabs = self.engine.cross_university_collaborations(top_n=5)
        self.assertTrue(len(collabs) >= 1)
        for pair in collabs:
            self.assertNotEqual(pair["university_1"], pair["university_2"])

    def test_query_9_rare_fields(self):
        rares = self.engine.rare_fields(max_universities=1)
        rare_names = {r["field"] for r in rares}
        self.assertIn("Cybersecurity", rare_names)
        self.assertNotIn("Machine Learning", rare_names)

    def test_query_10_recommend_advisors(self):
        recs = self.engine.recommend_advisors(["Machine Learning", "Deep Learning"], university_filter="BTU")
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["name"], "Ahmet Yilmaz")
        self.assertAlmostEqual(recs[0]["score"], 2 / 3, places=4)


if __name__ == "__main__":
    unittest.main()