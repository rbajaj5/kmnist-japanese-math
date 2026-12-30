"""Independent checks of the matching rules, rejection witnesses and fits."""
from collections import Counter, defaultdict
import csv
import gzip
import unittest

from check_matched import ROOT, Checker, fit
from growth import load
import matched as m
import nearest_bound
import triad
import valency as v


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x = triad.Inputs()
        cls.checks = {s: Checker(cls.x.pages, s) for s in ("LR", "RL")}
        cls.proofs = load("matched_proofs.json.gz")
        with gzip.open(ROOT/"matched_draws.csv.gz", "rt", encoding="utf-8") as fh:
            cls.rows = {r["case"]: r for r in csv.DictReader(fh)}

    @staticmethod
    def ids(row):
        return tuple(int(row[f"id_for_{w}"]) for w in m.SLOTS)

    def test_pools(self):
        counts = self.x.counts
        nearest = m.pools(counts, "nearest")
        self.assertEqual(nearest, nearest_bound.nearest_pools(counts))
        self.assertEqual([w for w, p in zip(m.SLOTS, nearest) if len(p) == 1],
                         [206, 249, 143, 115])
        self.assertEqual({w: counts[p[0]] - counts[w] for w, p in zip(m.SLOTS, nearest)
                          if counts[p[0]] != counts[w]}, {249: 2, 143: -2})
        for w, p in zip(m.SLOTS, m.pools(counts, "band")):
            self.assertEqual(p, sorted(u for u in counts if u not in m.SLOTS
                                       and 10*abs(counts[u]-counts[w]) <= counts[w]))
        for name in m.SEEDS:
            for i, ids in enumerate(m.draws(counts, name, 5)):
                self.assertEqual(self.ids(self.rows[f"{name}-{i}"]), ids)
                self.assertTrue(set(ids).isdisjoint(m.SLOTS))
                self.assertEqual(len(set(ids)), 15)
                self.assertEqual(sum(counts[u] for u in ids), 1273)
        with self.assertRaises(ValueError):
            m.encode(self.x, [1]*15)

    def test_all_rejections_without_bitsets(self):
        # Recompute every reported width directly from sets of neighbors.
        needed = {int(r["unmarked_input_id"]) for r in self.rows.values() if r["lower"]}
        neighbors = {}
        pos = 0
        for t in self.x.trees:
            for j, w in enumerate(t):
                if w in needed:
                    neighbors[pos] = {u for i, u in enumerate(t) if 0 < abs(i-j) <= 8}
                pos += 1
        cache = {}
        seen = Counter()
        for row in self.rows.values():
            if not row["lower"]:
                self.assertIn(row["case"], self.proofs)
                continue
            side, w = row["reject_order"], int(row["unmarked_input_id"])
            if (side, w) not in cache:
                f = self.checks[side].f
                groups = defaultdict(list)
                for i in f.occurrences[w]:
                    groups[v.demand(f, i)].append(neighbors[i])
                cache[side, w] = groups
            ids = set(self.ids(row))
            paths = {p for p, windows in cache[side, w].items()
                     if any(ids.isdisjoint(win) for win in windows)}
            width = len(v.maxima(paths))
            self.assertEqual(width, int(row["lower"]))
            self.assertGreater(width, m.LIMITS[side])
            seen[row["case"].split("-")[0]] += 1
        self.assertEqual(seen, {"nearest": 10000, "band": 9956})

    def test_finalists(self):
        for key, target in [("band-114", (25, 26)), ("band-3880", (25, 24)),
                            ("band-8606", (26, 25))]:
            ids = self.ids(self.rows[key])
            stats = fit(self.x, ids, self.checks, self.proofs[key], nested=key == "band-8606")
            for prefix in ("triad", "binary"):
                self.assertEqual((stats[prefix+"_LR"], stats[prefix+"_RL"]), target)
        words = m.encode(self.x, ids, binary=True)
        f = self.checks["LR"].f
        self.assertEqual(m.extra_lower(triad.relabel(f, words)), 26)
        words[4470] += 1
        with self.assertRaises(ValueError):
            m.extra_lower(triad.relabel(f, words))


if __name__ == "__main__":
    unittest.main()
