"""Cross-check the 32,768 outcomes from raw trees without the grammar search."""
from collections import Counter, defaultdict
import csv
import gzip
from math import comb
import unittest

from growth import corpus, load
import subsets as s


class SubsetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary = load("subsets.json")
        cls.bits = {slot["id"]: 1 << i for i, slot in enumerate(cls.summary["slots"])}
        cls.words, cls.windows, cls.parents, cls.children = [], [], [], []
        for page in corpus()[0][:463]:
            for tree in page["trees"]:
                base = len(cls.words)
                for i, (word, h) in enumerate(tree):
                    cls.words.append(word)
                    cls.parents.append(-1 if h == -1 else base+h)
                    left = [base+j for j in range(i-1, -1, -1) if tree[j][1] == i]
                    right = [base+j for j in range(i+1, len(tree)) if tree[j][1] == i]
                    cls.children.append((left, right))
                    nearby = {u for j, (u, _) in enumerate(tree) if 0 < abs(j-i) <= 8}
                    cls.windows.append(sum(cls.bits.get(u, 0) for u in nearby))
        cls.core = sum(cls.bits[w] for w in [208, 1366, 172, 1439, 20, 449])

    def test_boundaries(self):
        a, b = self.bits[208], self.bits[172]
        self.assertEqual(list(s.contexts([[208, 208, 172], [15]], 1)), [a, a | b, a, 0])
        self.assertEqual(list(s.contexts([[208, 172]], 0)), [0, 0])
        self.assertEqual(self.windows[12209], b)
        self.assertEqual(self.words[12209-8], 172)
        self.assertEqual(self.summary["radius_seven_obstructions"], [12209])

    def test_every_mask(self):
        # A direct test of all three RL widths, independent of the six-cue rule.
        # Always-present maximal paths plus the exposed paths suffice.
        checks = {}
        for w in (15, 47, 249):
            paths = defaultdict(set)
            for i, word in enumerate(self.words):
                if word == w:
                    left, right = self.children[i]
                    d = "R"*len(right) + "L"*len(left) + ("$" if self.parents[i] < 0 else "")
                    paths[d].add(self.windows[i])
            fixed = {d for d, masks in paths.items() if 0 in masks}
            base = {d for d in fixed if not any(z != d and z.startswith(d) for z in fixed)}
            self.assertEqual(len(base), 24)
            others = [(d, windows) for d, windows in paths.items()
                      if all(not z.startswith(d) for z in base)]
            checks[w] = (base, others)
        counts = Counter()
        seen = set()
        with gzip.open(s.ROOT/"subsets.csv.gz", "rt", encoding="utf-8") as table:
            for row in csv.DictReader(table):
                m = int(row["mask"])
                self.assertNotIn(m, seen)
                seen.add(m)
                self.assertEqual(m.bit_count(), int(row["size"]))
                blocked = set()
                for w, (base, candidates) in checks.items():
                    extra = {d for d, windows in candidates if any(not h & m for h in windows)}
                    if extra:
                        paths = base | extra
                        width = sum(not any(z != d and z.startswith(d) for z in paths)
                                    for d in paths)
                        if width > 24:
                            blocked.add(w)
                if blocked:
                    self.assertEqual((row["outcome"], row["LR"], row["RL"]), ("miss", "", ""))
                    self.assertEqual(int(row["RL_lower"]), 25)
                    self.assertTrue(self.core & self.bits[int(row["missing_required_id"])] & ~m)
                else:
                    self.assertEqual((row["outcome"], row["LR"], row["RL"]), ("exact", "25", "24"))
                    self.assertEqual(m & self.core, self.core)
                    counts[m.bit_count()] += 1
        self.assertEqual(seen, set(range(1 << 15)))
        self.assertEqual(counts, {n: comb(9, n-6) for n in range(6, 16)})
        coverage = s.covered(self.windows)
        for m in (0, 1, self.core, self.core | 8, 32767):
            self.assertEqual(coverage[m], sum(bool(m & h) for h in self.windows))

    def test_shared_assignments(self):
        # Rebuild categories directly from the JSON results and parent pointers.
        def decode(term):
            return tuple((side, decode(arg)) for side, arg in term)

        proofs = load("subsets_proofs.json.gz")
        for order, limit in (("LR", 25), ("RL", 24)):
            results = [()] * len(self.words)
            for i, term in proofs[order]:
                self.assertTrue(0 <= i < len(results) and self.parents[i] >= 0)
                self.assertTrue(term and not results[i])
                results[i] = decode(term)
            classes = defaultdict(set)
            for i, word in enumerate(self.words):
                left, right = self.children[i]
                kids = left + right if order == "LR" else right + left
                cat = tuple(("L" if j < i else "R", results[j]) for j in kids) + results[i]
                if not self.windows[i] & self.core:
                    classes[word, 0].add(cat)
                if self.windows[i]:
                    classes[word, 1].add(cat)
                if self.parents[i] == -1:
                    self.assertEqual(results[i], ())
            self.assertEqual(max(map(len, classes.values())), limit)


if __name__ == "__main__":
    unittest.main()
