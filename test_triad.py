"""Controls and independent checks for the three-cue recoding."""
from collections import Counter, defaultdict
import unittest

import check_triad as check
from growth import load
import triad as t
import valency as v


class Rules(unittest.TestCase):
    def test_neighbors(self):
        # The center cannot trigger itself. A single neighbor can trigger
        # the same family as the center, and distinct bits combine by OR.
        self.assertEqual(list(t.flags([206], 8)), [0])
        self.assertEqual(list(t.flags([206, 249, 1404, 206], 1)), [4, 3, 5, 2])
        self.assertEqual(list(t.flags([206, 206], 8)), [1, 1])
        self.assertEqual(list(t.flags([206, 426, 249], 0)), [0, 0, 0])
        self.assertEqual(list(t.flags([426, 1], 2)), [0, 0])  # 定義域 is distinct
        with self.assertRaises(ValueError):
            list(t.flags([206], -1))

    def test_literal_map(self):
        self.assertEqual(t.DIRECT, {206: "lakṣaṇa", 1404: "viprakarṣa", 249: "ānurūpya"})
        self.assertEqual(len(t.CUES), sum(map(len, t.GROUPS.values())))
        self.assertEqual(set(t.CUES.values()), {1, 2, 4})

    def test_bad_upper(self):
        pages = [{"counts": {"keep": 1}, "trees": [[[5, -1], [6, 0]]]}]
        c = check.Checker(pages, "LR")
        term = [["R", []]]
        for cert in ([[0, term]], [[1, term], [1, term]], [[1, [["X", []]]]], [[-1, term]]):
            with self.assertRaises(ValueError):
                c.upper(c.f.words, cert)
        with self.assertRaises(ValueError):
            c.upper([5], [])
        self.assertEqual(c.upper([5, 6], [[1, term]]),
                         {5: {(("R", (("R", ()),)),)}, 6: {(("R", ()),)}})


class Corpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x = t.Inputs()
        cls.proofs = load("triad_proofs.json.gz")

    def test_encoding(self):
        x = self.x
        for name, words in x.conditions():
            self.assertEqual(len(x.words), len(words))
            if name == "rename":
                self.assertEqual(len(set(words)), len(x.counts))
                self.assertEqual(sum(w != z for w, z in zip(x.words, words)), 622)
            elif name not in ("original", "pool"):
                self.assertEqual([w//8 for w in words], x.words)
                if name == "any8":
                    self.assertEqual([w%8 for w in words], [int(m > 0) for m in x.masks[8]])

    def test_marginals(self):
        x = self.x
        observed = x.split(x.masks[8])
        for group in ("global", "source"):
            alt = x.shuffle(group, 0)
            self.assertNotEqual(alt, observed)
            self.assertEqual(alt, x.shuffle(group, 0))
            self.assertEqual([w//8 for w in alt], x.words)
            self.assertEqual(Counter(alt), Counter(observed))
            if group == "source":
                self.assertEqual(Counter(zip(x.sources, alt)), Counter(zip(x.sources, observed)))

    def test_lva(self):
        words = self.x.split(self.x.masks[8])
        for order, k in [("LR", 25), ("RL", 26)]:
            c = check.Checker(self.x.pages, order)
            g = t.relabel(c.f, words)
            self.assertEqual(g.parent, c.f.parent)
            cert = self.proofs["window8_"+order]
            lex, _ = v.check(g, cert)
            self.assertEqual(c.upper(words, cert), lex)
            self.assertEqual(c.verify(words, cert)[0], k)

    def test_slot_bound(self):
        c = check.Checker(self.x.pages, "LR")
        words = self.x.split([m & 6 for m in self.x.masks[8]])
        g = t.relabel(c.f, words)
        self.assertEqual(v.lower(g)["k"], 25)
        self.assertTrue(check.slot_conflict(g, 25, *check.SLOT))
        self.assertFalse(check.slot_conflict(g, 26, *check.SLOT))
        self.assertFalse(check.slot_conflict(g, 25, 103037, 103037, 1))
        self.assertFalse(check.slot_conflict(g, 25, 103037, 131614, 99))
        cert = self.proofs["VA_LR"]
        with self.assertRaises(ValueError):
            c.verify(words, cert)
        self.assertEqual(c.verify(words, cert, special=True)[:2], (26, "slot"))
        # Reconstruct every lexical type from scratch and consume the arguments.
        result = [v.S] * len(words)
        for i, term in cert:
            result[i] = v.unpack(term)
        lex = defaultdict(set)
        for i, w in enumerate(words):
            cat = v.lexical(g, result, i)
            lex[w].add(cat)
            for child in g.children[i]:
                self.assertEqual(cat[0], ("L" if child < i else "R", result[child]))
                cat = cat[1:]
            self.assertEqual(cat, result[i])
            if g.parent[i] < 0:
                self.assertEqual(cat, v.S)
        self.assertEqual(c.upper(words, cert), lex)


if __name__ == "__main__":
    unittest.main()
