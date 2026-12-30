"""Murai's triangle. Verify the transcription, local parses and all erasure times."""
import argparse
import csv
from functools import reduce
from io import StringIO
import json
from math import comb
from operator import or_
from pathlib import Path

import valency as v

ROOT = Path(__file__).resolve().parent
UNITS = "〇𝍠𝍡𝍢𝍣𝍤𝍥𝍦𝍧𝍨"
TENS = "𝍩𝍪𝍫𝍬𝍭𝍮𝍯𝍰𝍱"


def decode(token):
    """Place-normalized counting rods, with an explicit zero in the units place."""
    if len(token) == 1 and token in UNITS[1:]:
        return UNITS.index(token)
    if len(token) == 2 and token[0] in TENS and token[1] in UNITS:
        return 10 * (1 + TENS.index(token[0])) + UNITS.index(token[1])
    raise ValueError(f"bad rod numeral {token!r}")


def read_plate():
    data = json.loads((ROOT / "murai.json").read_text(encoding="utf-8"))
    if len(data) != 8:
        raise ValueError("expected eight rows")
    rows = []
    for n, item in enumerate(data):
        row = list(map(decode, item["rods"]))
        if item["n"] != n or row != [comb(n, k) for k in range(n + 1)]:
            raise ValueError(f"check transcription in row {n}")
        rows.append(row)
    return rows


def interior(n):
    return [(r, k) for r in range(2, n + 1) for k in range(1, r)]


def recover(visible, missing):
    """Use only visible entries. A round consults the state before that round."""
    known, pending = dict(visible), set(missing)
    if pending & known.keys():
        raise ValueError("masked value supplied")
    rounds = 0
    while pending:
        ready = {(r, k): known[r-1, k-1] + known[r-1, k] for r, k in pending
                 if (r-1, k-1) in known and (r-1, k) in known}
        if not ready:
            raise ValueError("missing boundary or invalid shape")
        known.update(ready)
        pending.difference_update(ready)
        rounds += 1
    return known, rounds


def extrema(n, m):
    """Exact fastest and slowest times over masks of size m through row n."""
    total = comb(n, 2)
    if n < 1 or not 0 <= m <= total:
        raise ValueError("invalid triangle or mask size")
    for t in range(n):
        required = sum(j // (t + 1) for j in range(1, n))
        if total - required >= m:
            return t, min(m, n - 1)


def bit_column(i, width):
    """Bit b is 1 iff mask b erases cell i. Replicate a block of zeros and ones."""
    step = 1 << i
    bits = ((1 << step) - 1) << step
    for j in range(i + 1, width):
        bits |= bits << (1 << j)
    return bits


def game_values(columns, by_time):
    """Min-first and Max-first values at the empty mask for every horizon.

    For threshold t track the masks from which Min can force time <= t.
    For each additional move look up all legal successor bits in parallel.
    Values on masks with too few remaining cells are never queried at the root.
    """
    universe = (1 << (1 << len(columns))) - 1
    moves = [(1 << i, universe ^ bits) for i, bits in enumerate(columns)]
    fast = [0] * (len(columns) + 1)
    slow = [0] * (len(columns) + 1)
    good = 0
    for finished in by_time[:-1]:
        good |= finished
        a = b = good
        for d in range(1, len(columns) + 1):
            some = bad = 0
            not_a = universe ^ a
            for step, legal in moves:
                some |= (b >> step) & legal
                bad |= (not_a >> step) & legal
            a, b = some, universe ^ bad
            # Each failed integer threshold below the maximum adds one.
            fast[d] += 1 - (a & 1)
            slow[d] += 1 - (b & 1)
    return fast, slow


def solve(n):
    """Return mask counts by budget and rounds plus both game values."""
    if not 1 <= n <= 7:
        raise ValueError("bitset enumeration limited to rows 0 through 7")
    cells = interior(n)
    size = len(cells)
    pending = {cell: bit_column(i, size) for i, cell in enumerate(cells)}
    universe = (1 << (1 << size)) - 1

    pending_columns = list(pending.values())
    # Partition all mask IDs by popcount. Each big integer is a set of IDs.
    budgets = [universe]
    for erased in pending.values():
        budgets = [(same & (universe ^ erased)) | (prev & erased)
                   for same, prev in zip(budgets + [0], [0] + budgets)]

    counts = [[] for _ in budgets]
    by_time = []
    active = universe
    for _ in range(n):
        waiting = reduce(or_, pending.values(), 0)
        finished = active & ~waiting
        by_time.append(finished)
        for group, row in zip(budgets, counts):
            row.append((finished & group).bit_count())
        active = waiting
        # A cell stays pending iff at least one of its parents was pending.
        pending = {(r, k): bits & (pending.get((r-1, k-1), 0) | pending.get((r-1, k), 0))
                   for (r, k), bits in pending.items()}
    if active:
        raise AssertionError("unfinished masks")
    for m, row in enumerate(counts):
        times = [t for t, count in enumerate(row) if count]
        if sum(row) != comb(size, m) or (min(times), max(times)) != extrema(n, m):
            raise AssertionError(f"count or extremum mismatch for {m} erasures")
    fast, slow = game_values(pending_columns, by_time)
    return counts, fast, slow


def grammar(rows, order, split=False):
    """One tree per interior sum, with the result as the head of two arguments."""
    trees = []
    for r, k in interior(len(rows) - 1):
        left, right = rows[r-1][k-1:k+1]
        head = rows[r][k]
        if left + right != head:
            raise ValueError("wrong sum")
        trees.append([(left, 1), (("result", head) if split else head, -1), (right, 1)])
    if not trees:
        return 0
    f = v.forest([{"trees": trees, "counts": {"keep": len(trees)}}], order)
    if split or len(trees) == 1:
        lex, _ = v.check(f, [])
        return max(map(len, lex.values()))

    # A rigid type for 3 would identify the argument types for 1 and 2.
    # Then the type of 2 would strictly contain itself via the first tree.
    if [f.words[i:i+3] for i in range(0, 9, 3)] != [[1, 2, 1], [1, 3, 2], [2, 3, 1]]:
        raise ValueError("missing finite-type obstruction")
    # The generic prefix lower bound misses this cross-form obstruction.
    # Construct and reduce the all-S upper witness using the repository types.
    residuals = [v.S] * len(f.words)
    labels = [v.lexical(f, residuals, i) for i in range(len(f.words))]
    for i, children in enumerate(f.children):
        term = labels[i]
        for j in children:
            if term[0] != ("L" if j < i else "R", labels[j]):
                raise AssertionError("invalid application")
            term = term[1:]
        if term != v.S:
            raise AssertionError("non-atomic result")
    bound = max(len({labels[i] for i in occ}) for occ in f.occurrences.values())
    if bound != 2:
        raise AssertionError("upper certificate failed")
    return bound


def report():
    rows = read_plate()
    n = len(rows) - 1
    cells = {(r, k): x for r, row in enumerate(rows) for k, x in enumerate(row)}
    visible = {p: x for p, x in cells.items() if p[1] in (0, p[0])}
    if recover(visible, interior(n)) != (cells, n - 1):
        raise AssertionError("full reconstruction failed")
    for order in ("LR", "RL"):
        for split in (False, True):
            ks = [grammar(rows[:r+1], order, split) for r in range(2, n+1)]
            if ks != ([1]*6 if split else [1, 2, 2, 2, 2, 2]):
                raise AssertionError("unexpected valency")
    buf = StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["erased", "min_rounds", "max_rounds", "min_first", "max_first", "masks", "total_rounds"]
                    + [f"rounds_{i}" for i in range(n)])
    histogram, fast, slow = solve(n)
    for m, counts in enumerate(histogram):
        weight = sum(i * count for i, count in enumerate(counts))
        writer.writerow([m, *extrema(n, m), fast[m], slow[m], sum(counts), weight, *counts])
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    actual = report()
    if args.verify:
        if actual != (ROOT / "murai_times.csv").read_text(encoding="utf-8"):
            raise SystemExit("murai_times.csv differs from recomputation")
        print("Verified 36 numerals, LR/RL grammar certificates and 2,097,152 masks.")
    else:
        print(actual, end="")
