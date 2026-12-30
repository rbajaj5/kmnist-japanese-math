"""Reproduce the prefix measurements and check all supplied certificates."""
import argparse
from collections import Counter, defaultdict
import json
from math import comb
from pathlib import Path

from compile_ab import Compiler
import pairs
import rigid
import valency as v

ROOT = Path(__file__).resolve().parent


def read(file):
    return json.loads((ROOT / file).read_text(encoding="utf-8"))


def profile(f, certificate):
    lex, labels = v.check(f, certificate)
    witness = v.lower(f)
    if max(map(len, lex.values())) != witness["k"]:
        raise AssertionError("certificate mismatch")
    fixed = max(len({f.path[i] for i in occ}) for occ in f.occurrences.values())
    return dict(minimum=witness["k"], fixed_S=fixed, form_types=sum(map(len, lex.values())),
                changed_residuals=len(certificate), lower=witness), lex, labels


def subsets(pages, k):
    """Three pages suffice and each is necessary for attaining the full LR value."""
    omit = read("omit.json")
    required = sorted(map(int, omit))
    only = v.forest([pages[p-2] for p in required])
    witness = v.lower(only)
    if witness["k"] != k or witness["cycle"] is not None:
        raise AssertionError("the proposed subset does not force k by width")
    other = {}
    for p in required:
        f = v.forest(pages[:p-2] + pages[p-1:])
        other[str(p)] = profile(f, omit[str(p)])[0]["minimum"]
        if other[str(p)] >= k:
            raise AssertionError("page not necessary")
    counts = v.order_sensitivity(pages, witness["word"], k)
    for n, count, total in counts:
        if count * comb(len(pages), len(required)) != total * comb(n, len(required)):
            raise AssertionError("width count disagrees with omission certificates")
    return dict(printed_pages=required, lower=witness, minimum_after_omitting=other,
                n_attaining_total=counts)


def measure(materialize=False):
    pages, types, records = map(read, ("trees.json", "types.json", "pairs.json"))
    if len(pages) != len(types) or len(types) != len(records):
        raise ValueError("prefix snapshots differ in length")
    stats = sum((Counter(p["counts"]) for p in pages), Counter())
    grid = pairs.verify(records)
    rows, support = [], set()
    for n, (cert, record, pair_row) in enumerate(zip(types, records, grid), 1):
        f = v.forest(pages[:n])
        lr, lex, labels = profile(f, cert["LR"])
        rl = profile(v.forest(pages[:n], "RL"), cert["RL"])[0]
        # Rebuild each prefix's LR recoding using that prefix's lexicon only.
        encoded = Compiler(lex).report(f, labels, materialize and n == len(pages))
        support.update(tuple(e) for e in record["new_edges"])
        left, right = defaultdict(list), defaultdict(list)
        for j, (xs, ys) in enumerate(record["cover"]):
            for x in xs:
                left[x].append(j)
            for y in ys:
                right[y].append(j)
        page, tokens, edges, nx, ny, k, rectangles = pair_row
        fragment = dict(tokens=tokens, distinct=edges, left=nx, right=ny, minimum=k,
                        rectangles=rectangles, rigid=rigid.certify(left, right, support))
        rows.append(dict(n=n, through_page=page, tokens=len(f.words),
                         forms=len(f.occurrences), trees=f.parent.count(-1),
                         LR=lr, RL=rl, rigid_LR=encoded, pairs=fragment))
    return dict(parse_counts=dict(stats), prefixes=rows,
                LR_subsets=subsets(pages, rows[-1]["LR"]["minimum"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify", action="store_true", help="compare against k_results.json")
    ap.add_argument("--materialize", action="store_true",
                    help="also instantiate all distinct final LR codewords one at a time")
    args = ap.parse_args()
    report = measure(args.materialize)
    if args.verify:
        if report != read("k_results.json"):
            raise SystemExit("measurements differ from k_results.json")
        print("Verified all prefix measurements, subset counts and rigid recoding costs.")
    else:
        print(json.dumps(report, indent=2))
