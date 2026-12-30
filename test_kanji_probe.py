"""Checks for the text pipeline, ranking, reproducibility and snapshot format."""

from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import unittest

import kanji_probe as kp

ROOT = Path(__file__).resolve().parent


def direct(rows, mode):
    """Small independent ranker using literal feature intersections and fractions."""
    vectors = [kp.features(l, r, mode) for _, _, l, r in rows]
    counts = {}
    for i, (page, label, _, _) in enumerate(rows):
        hits = counts.setdefault(str(page), [0, 0, 0])
        train = [(j, r[1]) for j, r in enumerate(rows) if r[0] != page]
        freq = Counter(a for j, a in train)
        if not freq[label]:
            continue
        best = dict.fromkeys(freq, Fraction(0))
        for j, answer in train:
            u, v = vectors[i], vectors[j]
            if u and v:
                similarity = Fraction(len(u & v)**2, len(u)*len(v))
                best[answer] = max(best[answer], similarity)
        rank = sorted(freq, key=lambda a: (-best[a], -freq[a], a))
        hits[0] += 1
        hits[1] += label == rank[0]
        hits[2] += label in rank[:5]
    return counts


class TextTests(unittest.TestCase):
    def test_classes_and_normalization(self):
        self.assertEqual(kp.KMNIST, set("おきすつなはまやれを"))
        self.assertFalse(any(kp.HAN.fullmatch(c) for c in kp.KMNIST))
        self.assertEqual(kp.clean("カ\u3099<visual_element>画像</visual_element>"), "ガ")

    def test_masks_and_boundaries(self):
        pages = ["左の自然数と右"]
        self.assertEqual(list(kp.records(pages, "whole_run")), [(2, "自然数", "左の", "と右")])
        self.assertEqual(list(kp.records(pages, "last_character")), [(2, "数", "左の自然", "と右")])
        self.assertFalse(list(kp.records(["一\n二", "三、四"], "whole_run")))

    def test_budget_applies_after_window_on_each_side(self):
        self.assertNotEqual(kp.features("を", "", "kmnist"), kp.features("", "を", "kmnist"))
        self.assertFalse(kp.features("を" + "空"*12, "", "kmnist"))
        v = kp.features("外の内", "右と左", "kanji_1")
        self.assertIn((0, 2, "内の"), v)
        self.assertIn((1, 2, "右と"), v)
        self.assertNotIn((0, 1, "外"), v)
        self.assertNotIn((1, 1, "左"), v)

    def test_no_training_on_held_page(self):
        r = kp.run(["面積の計算と面積", "半径の計算"])
        self.assertEqual(r["whole_run"]["all_positions"], 5)
        for mode in kp.MODES:
            scores = r["whole_run"]["modes"][mode]
            self.assertEqual((scores["eligible"], scores["top5"]), (2, 2))

    def test_exact_ties(self):
        # The query (size 8) overlaps two vectors by 6/9 and 4/4.
        # Both squared cosines equal 1/2. Answer 0 wins in Unicode order.
        data = {"page": [2, 3, 3], "answer": [0, 1, 0], "focus": [0],
                "modes": {"toy": {"sizes": [8, 9, 4],
                                   "shared": [[4, [0, 1]], [2, [0, 2]], [2, [0, 1, 2]]]}}}
        self.assertEqual(kp.evaluate(data, "toy")["p11_compatibility_ranks"], [1])
        self.assertEqual(kp.evaluate(data, "toy", legacy=True)["p11_compatibility_ranks"], [2])
        # A more frequent training answer wins even with no shared features.
        r = kp.run(["三角", "三角。平方。平方"])
        self.assertEqual(r["whole_run"]["modes"]["frequency"]["by_page_n_top1_top5"]["2"],
                         [1, 0, 1])

    def test_against_direct_ranker(self):
        pages = json.loads((ROOT / "example.json").read_text(encoding="utf-8"))
        report = kp.run(pages)
        for task in kp.TASKS:
            rows = list(kp.records(pages, task))
            for mode in kp.MODES:
                self.assertEqual(direct(rows, mode),
                                 report[task]["modes"][mode]["by_page_n_top1_top5"])

    def test_empty_and_malformed_inputs(self):
        self.assertEqual(kp.run(["", ""])["whole_run"]["all_positions"], 0)
        for bad in ("集合", ["集合"], [1, "面積"]):
            with self.assertRaises(ValueError):
                kp.run(bad)

    def test_focus_uses_only_eligible_occurrences(self):
        r = kp.run(["両立的"] + [""]*8 + ["両立的、両立的"])
        for mode in kp.MODES:
            self.assertEqual(r["whole_run"]["modes"][mode]["p11_compatibility_ranks"], [1, 1])


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packet = kp.read_snapshot()
        cls.saved = json.loads(kp.SCORES.read_text(encoding="utf-8"))

    def test_numeric_snapshot(self):
        # Verify the numbers themselves, in addition to the score check.
        self.assertEqual(kp.sha256(kp.encode(self.packet)).hexdigest(),
                         "285606dba88ba992dc7a312f9dbc9a25c3e3135b51c00e53859bf7b45fdaf675")
        for task in kp.TASKS:
            d = self.packet[task]
            self.assertEqual(len(d["page"]), 917)
            self.assertEqual(len(d["answer"]), 917)
            self.assertEqual(set(d["page"]), set(range(2, 20)))
            self.assertEqual(set(d["modes"]), set(kp.MODES))
            for mat in d["modes"].values():
                remaining = mat["sizes"].copy()
                self.assertEqual(len(remaining), 917)
                for weight, group in mat["shared"]:
                    self.assertGreater(weight, 0)
                    self.assertEqual(group, sorted(set(group)))
                    self.assertGreater(len({d["page"][i] for i in group}), 1)
                    for i in group:
                        remaining[i] -= weight
                self.assertGreaterEqual(min(remaining), 0)

    def test_full_replay(self):
        self.assertEqual(kp.score(self.packet), self.saved)
        for task, n in zip(kp.TASKS, [641, 833]):
            for mode in kp.MODES:
                row = self.saved[task]["modes"][mode]
                self.assertEqual(row["eligible"], n)
                self.assertTrue(0 <= row["top1"] <= row["top5"] <= n)

    def test_historical_tie(self):
        report = kp.score(self.packet, legacy=True)
        self.assertEqual(kp.sha256(kp.encode(report)).hexdigest(),
                         "e16cb099abd712d11a5fddcd8a43a1be33af9477d1d3bf0d67b387176d4ca8a5")
        r = report["last_character"]["modes"]["kmnist"]
        self.assertEqual(r["top5"], 153)
        self.assertEqual(r["by_page_n_top1_top5"]["16"], [52, 3, 9])
        r["top5"] -= 1
        r["by_page_n_top1_top5"]["16"][2] -= 1
        self.assertEqual(r, self.saved["last_character"]["modes"]["kmnist"])


if __name__ == "__main__":
    unittest.main()
