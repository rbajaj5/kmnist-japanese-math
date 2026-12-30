"""Certificates, structural constraints and small independent language checks."""
from itertools import product
import unittest

from compile_ab import Compiler
from measure_k import read, subsets
import rigid
import valency as v


def page(*trees):
    return {"trees": list(trees), "counts": {"keep": len(trees)}}


def direct(lex, word):
    """AB membership by a separate chart over the original ambiguous lexicon."""
    chart = {(i, i+1): lex[w] for i, w in enumerate(word)}
    for size in range(2, len(word)+1):
        for i in range(len(word)+1-size):
            j = i+size
            out = set()
            for k in range(i+1, j):
                left, right = chart[i, k], chart[k, j]
                out.update(t[1:] for t in left if t and t[0][0] == "R" and t[0][1] in right)
                out.update(t[1:] for t in right if t and t[0][0] == "L" and t[0][1] in left)
            chart[i, j] = out
    return v.S in chart.get((0, len(word)), set())


def greibach(compiler, word):
    states = {(0,)}
    for w in word:
        states = {s[:-1] + r[1:] for s in states if s
                  for r in compiler.roles(w) if r[0] == s[-1]}
    return () in states


class StructureTests(unittest.TestCase):
    def test_all_prefixes_and_deletions(self):
        pages, certificates = read("trees.json"), read("types.json")
        self.assertEqual(len(certificates), len(pages))
        for order, expected in [("LR", [3, 4, 4] + [5]*4 + [8]*11),
                                ("RL", [2, 3, 3, 4, 4, 5, 5] + [7]*7 + [8]*4)]:
            for n, k in enumerate(expected, 1):
                f = v.forest(pages[:n], order)
                lex, _ = v.check(f, certificates[n-1][order])
                self.assertEqual(k, max(map(len, lex.values())))
        self.assertEqual(subsets(pages, 8)["printed_pages"], [5, 8, 9])

    def test_cycle_of_equal_types(self):
        # Two identical forms. The child consumes nothing. A single
        # shared type would require X = X\ S, impossible for finite terms.
        f = v.forest([page([[1, 1], [1, -1]])])
        self.assertEqual(v.lower(f)["cycle"], [1, 0, 0])
        self.assertEqual(len(v.check(f, [])[0][1]), 2)

    def test_observed_root_arities(self):
        trees = [[[1, j]]*j + [[2, -1]] for j in range(10)]
        for n in range(1, 11):
            f = v.forest([page(*trees[:n])])
            self.assertEqual(v.lower(f)["k"], n)
            v.check(f, [])

    def test_malformed_data(self):
        for tree in ([[0, -1], [1, -1]], [[1, 0]], [[2, -1], [3, 1]],
                     [[1, 2], [2, 3], [3, 3], [4, -1]]):
            with self.assertRaises(ValueError):
                v.forest([page(tree)])
        f = v.forest([page([[1, 1], [2, -1]])])
        for bad in ([[1, [["L", []]]]], [[0, [["X", []]]]], [[-1, [["R", []]]]]):
            with self.assertRaises(ValueError):
                v.check(f, bad)
        with self.assertRaises(ValueError):
            v.check(v.forest(read("trees.json")), [])


class CompilationTests(unittest.TestCase):
    def test_recursive_left_and_right_applications(self):
        s = v.S
        l, r = (("L", s),), (("R", s),)
        for lex in ({"a": {l, r}, "b": {s}}, {"a": {s, l+r}, "b": {r, l}},
                    {"a": {s, (("L", r),)}, "b": {r, (("R", l),)}}):
            compiler = Compiler(lex)
            for n in range(7):
                for w in product(lex, repeat=n):
                    self.assertEqual(direct(lex, w), greibach(compiler, w), w)

    def test_compiler_to_rigid_chart(self):
        lex = {"a": {v.S}, "b": {(("L", v.S),), (("R", v.S),)}}
        compiler = Compiler(lex)
        code = {key: compiler.codeword(key) for key in lex}
        for n in range(4):
            for word in product(lex, repeat=n):
                encoded = sum((code[w] for w in word), ())
                self.assertEqual(direct(lex, word), rigid.phi_atom(0) in rigid.reductions(encoded))


if __name__ == "__main__":
    unittest.main()
