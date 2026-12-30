"""Independent checks of pair extraction, covers and lower obstructions."""
from collections import Counter
from itertools import combinations, product
import json
import unittest

from pairs import SNAPSHOT, extract, feasible, valency, verify


class PairTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = json.loads(SNAPSHOT.read_text(encoding="utf-8"))

    def test_extraction(self):
        pages = ["計算して計算して。数の集合、は。面積を", "面積を計算する"]
        a, b = extract(pages)
        self.assertEqual((a["tokens"], len(a["new_edges"])), (3, 2))
        self.assertEqual((b["tokens"], len(b["new_edges"])), (2, 1))
        self.assertEqual(extract(["計算 する。面積\nを。数は。"])[0]["tokens"], 0)

    def test_fourth_corner(self):
        edges = {(1, 3), (1, 4), (2, 3)}
        self.assertFalse(feasible(edges, 1))
        self.assertTrue(feasible(edges, 2))
        with self.assertRaises(ValueError):
            valency([[[1, 2], [3, 4]]], edges)
        self.assertTrue(feasible(edges | {(2, 4)}, 1))

    def test_prefix_minima(self):
        rows = verify(self.records)
        self.assertEqual([k for *_, k, count in rows], [1, 2, 2, 2] + [3]*14)
        self.assertEqual(rows[-1][:6], (19, 564, 414, 282, 105, 3))

    def test_three_star_obstructions(self):
        edges = set()
        for record in self.records:
            edges.update(map(tuple, record["new_edges"]))
            if not 6 <= record["page"] <= 13:
                continue
            rows, cols = record["obstruction"]
            sub = edges.intersection(product(rows, cols))
            degree = Counter(v for edge in sub for v in edge)
            # No 4-cycle implies every rectangle is a star.
            for x, y in combinations(rows, 2):
                self.assertLessEqual(sum((x, z) in sub and (y, z) in sub for z in cols), 1)
            core = {v for v in degree if degree[v] >= 3}
            internal = sum(x in core and y in core for x, y in sub)
            self.assertEqual((len(core), internal), (8, 9))

    def test_final_obstruction(self):
        edges = set()
        for record in self.records:
            edges.update(map(tuple, record["new_edges"]))
            if record["page"] < 14:
                continue
            rows = [4, 39, 170, 207, 238, 5]
            cols = [374, 350, 287, 313, 360, 315]
            observed = ["".join(s for s, v in zip("abcdef", cols) if (u, v) in edges)
                        for u in rows]
            self.assertEqual(observed, ["a", "adf", "ace", "ae", "abcef", "f"])


if __name__ == "__main__":
    unittest.main()
