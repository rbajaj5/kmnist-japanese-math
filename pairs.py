"""Exact lexical valency on a closed bipartite fragment of Japanese prose.

Run without arguments to verify certificates using only the standard library.
Use --solve to rerun the optional SciPy MILP. The two procedures are independent.
"""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import re

SNAPSHOT = Path(__file__).with_name("pairs.json")


def extract(pages):
    """Return anonymized page supports and token counts in printed order."""
    from kanji_probe import KANJI_RUN, clean

    def pairs(text):
        text = clean(text)
        for m in KANJI_RUN.finditer(text):
            tail = re.match(r"[ぁ-ゖ]+", text[m.end():])
            if tail:
                yield m.group(), tail.group()

    raw = [list(pairs(s)) for s in pages]
    left = sorted({x for page in raw for x, _ in page})
    right = sorted({y for page in raw for _, y in page})
    ids = {s: i for i, s in enumerate(left + right, 1)}
    seen = set()
    output = []
    for n, page in enumerate(raw, 2):
        support = {(ids[x], ids[y]) for x, y in page}
        output.append(dict(page=n, tokens=len(page),
                           new_edges=[list(e) for e in sorted(support - seen)]))
        seen.update(support)
    return output


def valency(rectangles, edges):
    """Test both inclusions and count lexical assignments per token."""
    used = Counter()
    accepted = set()
    for rows, cols in rectangles:
        if not rows or not cols or len(set(rows + cols)) != len(rows + cols):
            raise ValueError("empty or repeated rectangle vertices")
        used.update(rows + cols)
        accepted.update(product(rows, cols))
    if accepted != edges:
        raise ValueError("rectangle union differs from the observed support")
    return max(used.values(), default=0)


def feasible(edges, k):
    """Exact small-instance decision by assigning one rectangle to each edge.

    Every cover admits such an assignment. Shrinking each rectangle to the
    endpoints of its assigned edges never increases its load. Rectangle names
    are interchangeable, so only one new name need be tried at each step.
    """
    degree = Counter(t for edge in edges for t in edge)
    order = sorted(edges, key=lambda e: (sum(degree[v] for v in e), e))

    def visit(i, boxes, load):
        if i == len(order):
            return True
        u, v = order[i]
        if any(u in left and v in right for left, right in boxes):
            return visit(i + 1, boxes, load)
        for j, (left, right) in enumerate(boxes + [(set(), set())]):
            extra = {u, v} - left - right
            if any(load[z] >= k for z in extra):
                continue
            if any((u, y) not in edges for y in right):
                continue
            if any((x, v) not in edges for x in left):
                continue
            widened = boxes[:j] + [(left | {u}, right | {v})] + boxes[j+1:]
            load.update(extra)
            if visit(i + 1, widened, load):
                return True
            load.subtract(extra)
        return False

    return visit(0, [], Counter())


def solve(edges):
    """Optional MILP giving an optimal cover. No solver is needed to check it."""
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix

    if not edges:
        return 0, []
    neighbors = defaultdict(set)
    for x, y in sorted(edges):
        neighbors[x].add(y)
    # Every maximal nonempty rectangle has as its column set an intersection
    # of row neighborhoods. Subrectangles of one maximal box may be merged.
    columns = set()
    for row in neighbors.values():
        columns |= {frozenset(row)} | {ys & row for ys in columns if ys & row}
    boxes = []
    constraints, upper = defaultdict(dict), {}
    size = 1  # column zero minimizes the maximum vertex load
    for ys in sorted(map(sorted, columns)):
        xs = [x for x in neighbors if set(ys) <= neighbors[x]]
        member = {}
        for v in xs + ys:
            member[v] = size
            constraints["load", v][size] = 1
            constraints["load", v][0] = -1
            upper["load", v] = 0
            size += 1
        boxes.append((xs, ys, member))
        for x, y in product(xs, ys):
            # Coverage implies both assignments. Additional covered pairs
            # automatically remain inside the maximal box.
            constraints["edge", x, y][size] = -1
            upper["edge", x, y] = -1
            for v in (x, y):
                constraints[size, v] = {size: 1, member[v]: -1}
                upper[size, v] = 0
            size += 1
    matrix = lil_matrix((len(constraints), size))
    for i, row in enumerate(constraints.values()):
        for j, coefficient in row.items():
            matrix[i, j] = coefficient
    objective = np.zeros(size)
    objective[0] = 1
    limits = Bounds(0, np.r_[len(edges), np.ones(size-1)])
    result = milp(objective, integrality=np.ones(size), bounds=limits,
                  constraints=LinearConstraint(matrix.tocsr(), -np.inf,
                                               [upper[r] for r in constraints]),
                  options={"mip_rel_gap": 0.0})
    if not result.success:
        raise RuntimeError(result.message)
    cover = []
    for xs, ys, member in boxes:
        rows = [x for x in xs if result.x[member[x]] > 0.5]
        cols = [y for y in ys if result.x[member[y]] > 0.5]
        if rows and cols:
            cover.append([rows, cols])
    k = valency(cover, edges)
    if k != round(result.fun):
        raise ValueError("MILP did not produce its reported bound")
    return k, cover


def verify(records, rerun=False):
    seen = set()
    total = 0
    summary = []
    for n, entry in enumerate(records, 2):
        new = {tuple(e) for e in entry["new_edges"]}
        if (entry["page"] != n or new & seen or len(new) != len(entry["new_edges"])
                or len(new) > entry["tokens"]):
            raise ValueError("inconsistent page data")
        seen.update(new)
        total += entry["tokens"]
        left, right = map(set, zip(*seen))
        if left & right:
            raise ValueError("row and column alphabets must be disjoint")
        k = valency(entry["cover"], seen)
        if not k or k != entry["k"]:
            raise ValueError("upper certificate mismatch")
        a, b = entry["obstruction"]
        if not set(a) <= left or not set(b) <= right:
            raise ValueError("unknown witness vertices")
        induced = seen.intersection(product(a, b))
        if feasible(induced, k - 1):
            raise ValueError("lower certificate admits a smaller cover")
        if rerun and solve(seen)[0] != k:
            raise ValueError("MILP disagrees with certificates")
        summary.append((n, total, len(seen), len(left), len(right), k, len(entry["cover"])))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solve", action="store_true", help="also rerun the SciPy MILP")
    parser.add_argument("--pages", type=Path, help="check the original transcription")
    args = parser.parse_args()
    records = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    if args.pages:
        raw = json.loads(args.pages.read_text(encoding="utf-8"))
        if extract(raw) != [{k: r[k] for k in ("page", "tokens", "new_edges")} for r in records]:
            raise SystemExit("transcription does not reproduce the page supports")
    print("page tokens edges stems tails K rectangles")
    for row in verify(records, args.solve):
        print(*row)


if __name__ == "__main__":
    main()
