"""Small deterministic cross-checks, separate from the full growth replay."""
from itertools import combinations
import unittest

import growth
import valency as v
from compile_ab import Compiler
from count_rigid import CountedCompiler
from drop_widths import deletion_widths
from prefix_bounds import prefix_bounds
from rigid import role_length
from search_types import search


class Extended(unittest.TestCase):
    def test_original_prefixes(self):
        pages = growth.load("trees.json")
        sizes = [sum(map(len, p["trees"])) for p in pages]
        for order in ("LR", "RL"):
            f = v.forest(pages, order)
            for n, (lb, _) in enumerate(prefix_bounds(f, sizes), 1):
                short = v.forest(pages[:n], order)
                self.assertEqual(v.lower(short), lb)
                cert = search(short, lb["k"])
                self.assertIsNotNone(cert)
                v.check(short, cert)

    def test_disjoint_sources(self):
        pages, units = growth.corpus()
        self.assertEqual((len(pages), len(units)), (865, 865))
        docs = [u["source"] for u in units[:463]]
        self.assertEqual(len(set(docs)), 71)
        for side, expected in [("LR", 206), ("RL", 249)]:
            self.assertEqual(deletion_widths(pages[:463], docs, side)["full"], [28, [expected]])

    def test_fresh_pdf(self):
        data = growth.load("reextract.json")
        for side, k in [("LR", 8), ("RL", 9)]:
            f = v.forest(data["pages"], side)
            growth.checks(f, data["certificates"][side], k)
            self.assertEqual(len(f.words), 3632)

    def test_packed_rules(self):
        s = v.S
        l, r = (("L", s),), (("R", s),)
        types = [s, l, r, l+r, r+l, (("L", r),), (("R", l),)]
        lex = {i: set(xs) for i, xs in enumerate(combinations(types, 3))}
        a, b = Compiler(lex), CountedCompiler(lex)
        for x in a.cats:
            self.assertEqual(a.by_type[x], set(b.by_type[x]))
        for w, ts in lex.items():
            roles = a.roles(w)
            self.assertEqual(b.roles(w), roles)
            self.assertEqual(b.size(ts), (len(roles), role_length(roles)))

    def test_original_cost(self):
        f = v.forest(growth.load("trees.json"))
        lex, labels = v.check(f, growth.load("types.json")[-1]["LR"])
        self.assertEqual(CountedCompiler(lex).report(f, labels),
                         growth.load("k_results.json")["prefixes"][-1]["rigid_LR"])

    def test_bad_certificate(self):
        pages = growth.load("trees.json")
        f = v.forest(pages)
        with self.assertRaises(AssertionError):
            growth.checks(f, growth.load("types.json")[-1]["LR"], 7)
        with self.assertRaises(ValueError):
            list(prefix_bounds(f, [1]))


if __name__ == "__main__":
    unittest.main()
