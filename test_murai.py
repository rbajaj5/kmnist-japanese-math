"""Independent scalar checks for the Murai diagram experiment."""
from functools import cache
from itertools import combinations
from math import comb
import unittest

import murai as m


class Murai(unittest.TestCase):
    def test_rod_places(self):
        self.assertEqual(m.decode("𝍩〇"), 10)
        self.assertEqual(m.decode("𝍪𝍠"), 21)
        self.assertEqual(m.decode("𝍫𝍤"), 35)
        for token in ("", "〇", "𝍠𝍪", "𝍩", "𝍠𝍠", "3"):
            with self.assertRaises(ValueError):
                m.decode(token)

    def test_masks_and_threshold_games(self):
        for n in range(1, 6):
            cells = set(m.interior(n))
            plate = {(r, k): comb(r, k) for r in range(n+1) for k in range(r+1)}
            counts = [[0]*n for _ in range(len(cells)+1)]
            times = {}
            for erased in range(len(cells)+1):
                for subset in combinations(cells, erased):
                    mask = frozenset(subset)
                    known = {p: x for p, x in plate.items() if p not in mask}
                    result, turns = m.recover(known, mask)
                    self.assertEqual(result, plate)
                    times[mask] = turns
                    counts[erased][turns] += 1
            actual, first, second = m.solve(n)
            self.assertEqual(actual, counts)

            @cache
            def play(mask, remaining, minimize):
                if not remaining:
                    return times[mask]
                choose = min if minimize else max
                return choose(play(mask | {p}, remaining-1, not minimize)
                              for p in cells - mask)

            for budget in range(len(cells)+1):
                self.assertEqual(first[budget], play(frozenset(), budget, True))
                self.assertEqual(second[budget], play(frozenset(), budget, False))
            play.cache_clear()

    def test_full_table(self):
        self.assertEqual(m.report(), (m.ROOT / "murai_times.csv").read_text(encoding="utf-8"))

    def test_no_answer_leakage(self):
        with self.assertRaises(ValueError):
            m.recover({(2, 1): 2}, {(2, 1)})
        with self.assertRaises(ValueError):
            m.recover({}, {(2, 1)})
        self.assertEqual(m.recover({(1, 0): 3, (1, 1): 8}, {(2, 1)})[0][2, 1], 11)

    def test_twelve_erased(self):
        rows = m.read_plate()
        data = {(r, k): x for r, row in enumerate(rows) for k, x in enumerate(row)}
        cases = [({p for p in m.interior(7) if p[0] % 2}, 1),
                 ({p for p in m.interior(7) if p[1] <= 2} | {(7, 3)}, 6)]
        for mask, expected in cases:
            self.assertEqual(len(mask), 12)
            given = {p: x for p, x in data.items() if p not in mask}
            self.assertEqual(m.recover(given, mask), (data, expected))

    def test_thresholds_at_larger_depths(self):
        for n in (7, 10, 20):
            for t in range(n):
                mask = {p for p in m.interior(n) if (n - p[0] + 1) % (t + 1)}
                self.assertEqual(m.extrema(n, len(mask))[0], t)
                if len(mask) < comb(n, 2):
                    self.assertGreater(m.extrema(n, len(mask) + 1)[0], t)


if __name__ == "__main__":
    unittest.main()
