import json
import unittest
from collections import Counter
from search import ROOT, read, search, links


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.nodes = read("knowledge.csv")
        self.edges = read("relations.csv")
        self.books = {n["id"]: n["book"] for n in self.nodes}

    def test_snapshot(self):
        self.assertEqual(len(self.nodes), len(self.books))
        self.assertEqual(len(self.books), 1249)
        self.assertEqual(len({n["concept"] for n in self.nodes}), 1239)
        self.assertEqual(len({n["theme"] for n in self.nodes}), 49)
        self.assertEqual(Counter(self.books.values()), dict(zip(
            "一上 一下 二上 二下 三上 三下 四上 五上 六上".split(),
            [129, 136, 84, 107, 125, 91, 153, 258, 166])))

    def test_graph(self):
        self.assertEqual(len(self.edges), 2519)
        self.assertEqual(len({(e["source"], e["target"]) for e in self.edges}), 2519)
        self.assertEqual(sum(int(e["cross_book"]) for e in self.edges), 1101)
        for e in self.edges:
            a, b = e["source"], e["target"]
            self.assertNotEqual(a, b)
            self.assertEqual(int(e["cross_book"]), int(self.books[a] != self.books[b]))

    def test_lookup(self):
        self.assertEqual(search("n0505")[0]["book"], "三上")
        self.assertFalse(search("N0505", "一上"))
        self.assertTrue(any(e["target"] == "N1133" and e["relation"] == "深化"
                            for e in links("N0505")))

    def test_offline_copy(self):
        page = (ROOT / "index.html").read_text(encoding="utf8")
        data = json.JSONDecoder().raw_decode(page.split("const [nodes,edges]=", 1)[1])[0]
        self.assertEqual(data[0], [list(n.values()) for n in self.nodes])
        self.assertEqual(data[1], [[*list(e.values())[:3], int(e["cross_book"])]
                                  for e in self.edges])


if __name__ == "__main__":
    unittest.main()
