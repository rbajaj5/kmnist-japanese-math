"""Check the three-cue recoding and every matched control offline."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import io
import json
from pathlib import Path

from growth import load
from triad import Inputs, TRIALS, digest, relabel
import valency as v

ROOT = Path(__file__).resolve().parent
ORDERS = ("LR", "RL")
# Global zero-based parent positions and argument slot in the VA left-first fit.
SLOT = (103037, 131614, 1)


def width(f, ids):
    return v.maxima({v.demand(f, i) for i in ids})


def slot_conflict(f, k, first, second, slot):
    """When three forms saturate k, a shared parent type may be impossible."""
    if first == second or slot < 0 or f.words[first] != f.words[second]:
        return False

    def choices(i):
        paths = width(f, f.occurrences[f.words[i]])
        if len(paths) != k:
            return []
        return [p for p in paths if p.startswith(v.demand(f, i))]

    a, b = choices(first), choices(second)
    if len(a) != 1 or a != b:
        return False

    def possible_suffixes(i):
        if len(f.children[i]) <= slot:
            return []
        child = f.children[i][slot]
        return [p[len(f.path[child]):] for p in choices(child)]

    left, right = possible_suffixes(first), possible_suffixes(second)
    # Identical residual types have prefix-comparable known result spines.
    return bool(left and right) and not any(
        x.startswith(y) or y.startswith(x) for x in left for y in right)


class Checker:
    """Reuse the same validated projective forest for each output alphabet."""
    def __init__(self, pages, order):
        self.f = v.forest(pages, order)
        self.defaults = {p: tuple((d, v.S) for d in p) for p in set(self.f.path)}
        self.labels = [self.defaults[p] for p in self.f.path]

    def upper(self, words, cert):
        """Construct all lexical types from finite results and count by output form."""
        f = self.f
        if len(words) != len(f.words):
            raise ValueError("word count changed")
        residual = [v.S] * len(words)
        affected = set()
        for i, term in cert:
            if type(i) is not int or not 0 <= i < len(words) or f.parent[i] < 0:
                raise ValueError("bad position or non-atomic goal")
            if residual[i] or not term:
                raise ValueError("duplicate or empty assignment")
            residual[i] = v.unpack(term)
            affected.update((i, f.parent[i]))
        # Only these positions use a nondefault result or consume one.
        labels = self.labels.copy()
        for i in affected:
            labels[i] = v.lexical(f, residual, i)
        lex = defaultdict(set)
        for w, label in zip(words, labels):
            lex[w].add(label)
        return lex

    def verify(self, words, cert, special=False):
        lex = self.upper(words, cert)
        k = max(map(len, lex.values()))
        # Every form of width k must also have k constructed categories.
        candidates = {w: [] for w, cats in lex.items() if len(cats) == k}
        for i, w in enumerate(words):
            if w in candidates:
                candidates[w].append(i)
        winners = [w for w, ids in candidates.items() if len(width(self.f, ids)) == k]
        if special:
            g = relabel(self.f, words)
            if winners or not slot_conflict(g, k-1, *SLOT):
                raise ValueError("missing shared-slot obstruction")
            witness = "slot"
        else:
            if not winners:
                raise ValueError("unmatched upper bound")
            witness = "|".join(map(str, winners))
        return k, witness, sum(map(len, lex.values()))


def cases(x, quick=False):
    yield from x.conditions()
    if not quick:
        for group in ("global", "source"):
            for j in range(TRIALS):
                yield group+str(j), x.shuffle(group, j)


def search(f, special):
    """Optional rediscovery. No claim follows from an unsuccessful search."""
    from search_types import search as find
    k = v.lower(f)["k"]
    if special:
        if not slot_conflict(f, k, *SLOT):
            raise ValueError("cannot raise the lower bound")
        k += 1
    for seed, attempts in [(42594, 5), (79228, 90)]:
        cert = find(f, k, seed=seed, attempts=attempts, steps=850)
        if cert is not None:
            return cert
    raise RuntimeError("inconclusive witness search")


def compute(proofs, quick=False, fresh=False):
    x = Inputs()
    checks = {side: Checker(x.pages, side) for side in ORDERS}
    if any(check.f.words != x.words for check in checks.values()):
        raise ValueError("tree alignment")
    rows, scores = [], {}
    expected = set()
    for case, words in cases(x, quick):
        row = dict(case=case, forms=len(set(words)), sha256=digest(words))
        for side, check in checks.items():
            key = case+"_"+side
            expected.add(key)
            special = key == "VA_LR"
            if fresh:
                proofs[key] = search(relabel(check.f, words), special)
            k, witness, entries = check.verify(words, proofs[key], special)
            row[side] = k
            row[side+"_lower"] = witness
            row[side+"_entries"] = entries
        rows.append(row)
        scores[case] = [row[side] for side in ORDERS]
    if not quick and set(proofs) != expected:
        raise ValueError("extra or missing certificates")
    stats = x.summary()
    if not quick:
        stats["controls"] = {}
        a, b = scores["window8"]
        for group in ("global", "source"):
            pairs = [scores[group+str(j)] for j in range(TRIALS)]
            counts = {"trials": TRIALS}
            for i, side in enumerate(ORDERS):
                counts[side] = dict(sorted(Counter(str(p[i]) for p in pairs).items()))
            counts["at_or_below_window8"] = dict(
                LR=sum(l <= a for l, r in pairs), RL=sum(r <= b for l, r in pairs),
                both=sum(l <= a and r <= b for l, r in pairs))
            stats["controls"][group] = counts
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue(), stats


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    op = cli.add_mutually_exclusive_group()
    op.add_argument("--quick", action="store_true", help="omit shuffled controls")
    op.add_argument("--verify", action="store_true", help="replay all cases (default)")
    op.add_argument("--search", type=Path, help="generate new witnesses in a new directory")
    args = cli.parse_args()
    proofs = {} if args.search else load("triad_proofs.json.gz")
    table, stats = compute(proofs, quick=args.quick, fresh=bool(args.search))
    if args.search:
        args.search.mkdir()
        (args.search/"triad_proofs.json.gz").write_bytes(
            gzip.compress(json.dumps(proofs, separators=(",", ":")).encode(), mtime=0))
        (args.search/"triad.csv").write_text(table, encoding="utf-8")
        (args.search/"triad.json").write_text(
            json.dumps(stats, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        return
    view = (ROOT/"triad.csv").read_text(encoding="utf-8")
    summary = load("triad.json")
    if args.quick:
        view = "".join(view.splitlines(keepends=True)[:len(table.splitlines())])
        summary.pop("controls")
    if table != view or stats != summary:
        raise SystemExit("recoding results differ")
    print(f"Verified {len(table.splitlines())-1} recodings and controls in both orders.")
    if not args.quick:
        print(json.dumps(stats["controls"], indent=2))


if __name__ == "__main__":
    main()
