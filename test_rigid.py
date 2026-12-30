"""Independent checks of the rigid recoding and the AB chart."""

from itertools import combinations, product
import unittest

from rigid import GOAL, back, block, certify, div, reductions, role_block, role_length


def spans(word):
    """Small bottom-up reference parser with no renaming or agenda."""
    n = len(word)
    cells = {(i, i+1): {a} for i, a in enumerate(word)}
    for j in range(2, n+1):
        for i in range(j-2, -1, -1):
            out = set()
            for k in range(i+1, j):
                if (i, k) not in cells or (k, j) not in cells:
                    continue
                l, r = cells[i, k], cells[k, j]
                for a in l:
                    if isinstance(a, tuple) and a[0] == "/" and a[2] in r:
                        out.add(a[1])
                for b in r:
                    if isinstance(b, tuple) and b[0] == "\\" and b[1] in l:
                        out.add(b[2])
            if out:
                cells[i, j] = out
    return cells.get((0, n), set())


class RigidTests(unittest.TestCase):
    def test_primitive_application(self):
        self.assertEqual(reductions(()), set())
        self.assertEqual(reductions((div("s", "a"), "a")), {"s"})
        self.assertEqual(reductions(("a", back("a", "s"))), {"s"})
        self.assertFalse(reductions(("a", div("s", "a"))))

    def test_single_blocks(self):
        for side, lengths in (("L", [3, 41, 79]), ("R", [3, 37, 71])):
            for d, length in enumerate(lengths, 1):
                cats = block(side, range(d), "one")
                self.assertEqual(len(cats), length)
                qi = {div(("Q", i), ("Q", i)) for i in range(d)}
                expected = qi if side == "R" else {div(GOAL, q) for q in qi}
                self.assertEqual(reductions(cats), expected)
                self.assertEqual(spans(cats), expected)
                self.assertNotIn(GOAL, expected)

    def test_all_three_bit_codes(self):
        # Exactly 8 by 8 including one inert zero-degree terminal per side.
        ids = {i: [k for k in range(3) if i & (1 << k)] for i in range(8)}
        edges = {(x, y) for x, y in product(ids, repeat=2) if x & y}
        ls = {x: block("L", ids[x], x) for x in ids}
        rs = {y: block("R", ids[y], y) for y in ids}
        for x, y in product(ids, repeat=2):
            word = ls[x] + rs[y]
            result = reductions(word)
            self.assertEqual(result, spans(word))
            self.assertEqual(GOAL in result, (x, y) in edges)
            self.assertNotIn(GOAL, reductions(rs[y] + ls[x]))
        report = certify(ids, ids, edges)
        self.assertEqual(report["surface_pairs"], 64)
        self.assertEqual(report["positive_pairs"], 37)
        self.assertEqual(report["negative_pairs"], 27)
        self.assertEqual(report["output_alphabet"], 404)
        self.assertEqual(report["encoded_positions_distinct_edges"], 2526)

    def test_all_incidence_orders(self):
        # Any two ordered subsets of a common linear order, size <= 3 each,
        # have a union of size <= 6. Relabel that union in increasing order.
        ids = {v: v for d in range(4) for v in combinations(range(6), d)}
        edges = {(u, v) for u, v in product(ids, repeat=2) if set(u) & set(v)}
        report = certify(ids, ids, edges)
        self.assertEqual(report["surface_pairs"], len(ids)**2)
        self.assertEqual(report["positive_pairs"], len(edges))
        self.assertEqual(report["rigid_k"], 1)

    def test_reject_mismatch(self):
        with self.assertRaises(AssertionError):
            certify({"x": [1]}, {"y": [1]}, set())
        with self.assertRaises(AssertionError):
            certify({"x": [1]}, {"y": [2]}, {("x", "y")})
        with self.assertRaises(ValueError):
            block("R", [1, 1], "x")

    def test_longer_strings(self):
        left, right = block("L", [1, 2], "x"), block("R", [1], "y")
        for a, b, c in product([left, right], repeat=3):
            self.assertNotIn(GOAL, reductions(a+b+c))


class GreibachTests(unittest.TestCase):
    def test_all_role_length_pairs_and_triples(self):
        # Every slot has a distinct head. Some argument names are shared,
        # including self-dependency. A two-argument role consumes s before q.
        for size in (2, 3):
            for lengths in product((1, 2, 3), repeat=size):
                roles = [(p, "A", "B")[:n] for p, n in zip("ABC", lengths)]
                with self.subTest(lengths=lengths):
                    word = role_block(roles, "a")
                    self.assertEqual(len(word), role_length(roles))
                    goals = set()
                    for role in roles:
                        p = role[0]
                        full = div(div(div(p, p), div("A", "A")), div("B", "B"))
                        goals.add([div(p, p), full[1], full][len(role)-1])
                    self.assertEqual(reductions(word), goals)
                    self.assertEqual(spans(word), goals)

    def test_mixed_productions(self):
        # S -> a | a Q | a R Q, Q -> b, R -> c.
        a = role_block([("S",), ("S", "Q"), ("S", "Q", "R")], "a")
        b = role_block([("Q",)], "b")
        c = role_block([("R",)], "c")
        for tail in ((), b, c+b):
            self.assertIn(GOAL, reductions(a+tail))
            self.assertIn(GOAL, spans(a+tail))
        for tail in (c, b+c, b+b, c+c, c+b+c):
            self.assertNotIn(GOAL, reductions(a+tail))
            self.assertNotIn(GOAL, spans(a+tail))
        self.assertEqual(role_length([("S",), ("S", "Q"), ("S", "Q", "R")]), 79)
        self.assertEqual(role_length([("S",), ("S", "Q", "R"), ("S", "Q")]), 81)

    def test_repeated_atoms(self):
        # S -> a | a S | a S S permits every positive length.
        a = role_block([("S",), ("S", "S"), ("S", "S", "S")], "a")
        for n in range(1, 5):
            self.assertIn(GOAL, reductions(a*n))

    def test_linear_length(self):
        self.assertEqual(role_length([]), 1)
        self.assertEqual(role_length((("S", i, i) for i in range(10000))),
                         3+42*9999)
        for bad in [[("S",), ("S",)], [()], [("S", "Q", "R", "T")]]:
            with self.assertRaises(ValueError):
                role_length(bad)
            with self.assertRaises(ValueError):
                role_block(bad, "word")


if __name__ == "__main__":
    unittest.main()
