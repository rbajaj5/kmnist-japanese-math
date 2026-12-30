"""Certified least lexical valency for fixed functor–argument structures.

A category is a tuple of (direction, argument_type) pairs, outermost first.
() is the goal atom S. Every category in the upper certificates ends in S.
The lower bound allows arbitrary argument types and arbitrary atoms.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
from math import comb
from pathlib import Path
import random


ROOT = Path(__file__).resolve().parent
S = ()


@dataclass
class Forest:
    words: list
    parent: list
    children: list
    path: list
    occurrences: dict


def forest(pages, order="LR"):
    if order not in ("LR", "RL"):
        raise ValueError("unknown attachment order")
    words, parent, children, path = [], [], [], []
    occurrences = defaultdict(list)
    for page in pages:
        if page["counts"]["keep"] != len(page["trees"]):
            raise ValueError("inconsistent tree count")
        for tree in page["trees"]:
            base = len(words)
            if sum(h == -1 for _, h in tree) != 1:
                raise ValueError("expected one root")
            spans = [[] for _ in tree]
            for j in range(len(tree)):
                seen, i = set(), j
                while i != -1:
                    if not 0 <= i < len(tree) or i in seen:
                        raise ValueError("invalid parent or cycle")
                    seen.add(i)
                    spans[i].append(j)
                    i = tree[i][1]
            for i, (word, h) in enumerate(tree):
                if spans[i][-1] - spans[i][0] + 1 != len(spans[i]):
                    raise ValueError("nonprojective dependency")
                left = [j for j, (_, a) in enumerate(tree) if a == i and j < i][::-1]
                right = [j for j, (_, a) in enumerate(tree) if a == i and j > i]
                kids = left + right if order == "LR" else right + left
                lo = hi = i
                for j in kids:
                    if spans[j][-1] == lo - 1:
                        lo = spans[j][0]
                    elif spans[j][0] == hi + 1:
                        hi = spans[j][-1]
                    else:
                        raise ValueError("nonadjacent application")
                occurrences[word].append(base+i)
                words.append(word)
                parent.append(base+h if h >= 0 else -1)
                children.append([base+j for j in kids])
                path.append("".join("L" if j < i else "R" for j in kids))
    return Forest(words, parent, children, path, dict(occurrences))


def demand(f, i):
    return f.path[i] + ("$" if f.parent[i] < 0 else "")


def maxima(paths):
    return sorted(a for a in paths if not any(a != b and b.startswith(a) for b in paths))


def lower(f):
    """Incomparable result spines and, when applicable, a finite-term obstruction."""
    best = {"k": 0}
    for word, occ in f.occurrences.items():
        paths = maxima({demand(f, i) for i in occ})
        # With exactly len(paths) types, an occurrence matching a unique
        # maximal demand has to use that demand's sole lexical type.
        forced = {}
        for i in occ:
            options = [p for p in paths if p.startswith(demand(f, i))]
            if len(options) == 1:
                forced[i] = options[0]
        conflict = None
        for i, p in forced.items():
            for j, child in enumerate(f.children[i]):
                if forced.get(child) == p and len(f.path[child]) <= j:
                    # A child returns the suffix after its consumed arguments.
                    # With the parent's type, this suffix contains itself.
                    conflict = [i, child, j]
                    break
            if conflict:
                break
        k = len(paths) + int(conflict is not None)
        if k > best["k"]:
            best = {"k": k, "word": word, "maximal_paths": paths, "cycle": conflict}
    return best


def lexical(f, residuals, i):
    return tuple((d, residuals[j]) for d, j in zip(f.path[i], f.children[i])) + residuals[i]


def unpack(term):
    """Deserialize one finite type, rejecting undeclared primitive symbols."""
    if not isinstance(term, list):
        raise ValueError("bad result spine")
    out = []
    for side, arg in term:
        if side not in ("L", "R"):
            raise ValueError("unknown direction")
        out.append((side, unpack(arg)))
    return tuple(out)


def check(f, certificate):
    """Derive a lexicon from subtree results, then reduce each application."""
    residuals = [S] * len(f.words)
    for i, term in certificate:
        if not 0 <= i < len(f.words) or f.parent[i] < 0 or residuals[i] or not term:
            raise ValueError("invalid nondefault residual")
        residuals[i] = unpack(term)
    lexicon = defaultdict(set)
    labels = [lexical(f, residuals, i) for i in range(len(f.words))]

    def visit(i):
        cat = labels[i]
        lexicon[f.words[i]].add(cat)
        for child in f.children[i]:
            side = "L" if child < i else "R"
            if not cat or cat[0] != (side, visit(child)):
                raise ValueError("invalid application")
            cat = cat[1:]
        if cat != residuals[i]:
            raise ValueError("incorrect residual")
        return cat

    for i, h in enumerate(f.parent):
        if h == -1 and visit(i) != S:
            raise ValueError("non-atomic goal")
    if max(map(len, lexicon.values())) != lower(f)["k"]:
        raise ValueError("upper and lower bounds have not met")
    return dict(lexicon), labels


def discover(f, order):
    """Heuristic only. Every returned witness must pass check independently."""
    target = lower(f)["k"]
    rng = random.Random(42594)
    candidates = [word for word, occ in f.occurrences.items() if len(occ) > target]

    def groups(word):
        buckets = defaultdict(list)
        for i in f.occurrences[word]:
            buckets[lexical(f, residuals, i)].append(i)
        return buckets

    for _ in range(10):
        residuals = [S] * len(f.words)
        # For the reverse-order conflict, allow the same non-atomic
        # final argument across all occurrences of the affected root shape.
        conflict = lower(f)["cycle"]
        if conflict and order == "RL":
            root = conflict[0]
            for i in f.occurrences[f.words[root]]:
                if demand(f, i) == demand(f, root):
                    residuals[f.children[i][-1]] = tuple((s, S) for s in "RLLL")
        for _ in range(60):
            bad = [w for w in candidates if len(groups(w)) > target]
            if not bad:
                return json.loads(json.dumps([(i, r) for i, r in enumerate(residuals) if r]))
            word = rng.choice(bad)
            current = groups(word)
            moves = []
            for a, indices in current.items():
                if any(f.parent[i] == -1 for i in indices):
                    continue
                for b in current:
                    if a == b or any(b[:len(f.path[i])] != a[:len(f.path[i])] for i in indices):
                        continue
                    touched = {f.words[f.parent[i]] for i in indices} | {word}
                    old = [residuals[i] for i in indices]
                    for i in indices:
                        residuals[i] = b[len(f.path[i]):]
                    sizes = {w: len(groups(w)) for w in touched}
                    if sizes[word] < len(current):
                        loss = sum(max(0, s-target) for s in sizes.values()) - len(set(bad) & touched)
                        moves.append(((loss, sum(sizes.values()), rng.random()), indices, b))
                    for i, value in zip(indices, old):
                        residuals[i] = value
            if not moves:
                break
            _, indices, b = min(moves)
            for i in indices:
                residuals[i] = b[len(f.path[i]):]
    raise ValueError("search inconclusive. This is not a lower bound.")


def make_certificates(pages):
    result = []
    for n in range(1, len(pages)+1):
        row = {}
        for order in ("LR", "RL"):
            f = forest(pages[:n], order)
            row[order] = discover(f, order)
            check(f, row[order])
        result.append(row)
    return result


def order_sensitivity(pages, word, k):
    """Count subsets whose demands at this word alone force k by prefix width."""
    fragments = []
    for page in pages:
        f = forest([page])
        fragments.append({demand(f, i) for i in f.occurrences.get(word, [])})
    # Dynamic programming over distinct sets of demands preserves subset multiplicities.
    counts = Counter({(0, frozenset()): 1})
    for fragment in fragments:
        chosen = Counter()
        for (n, paths), c in counts.items():
            chosen[n+1, paths | fragment] += c
        counts.update(chosen)
    out = Counter()
    for (n, paths), c in counts.items():
        if len(maxima(paths)) == k:
            out[n] += c
    return [[n, out[n], comb(len(pages), n)] for n in range(1, len(pages)+1)]


if __name__ == "__main__":
    pages = json.loads((ROOT / "trees.json").read_text())
    certificates = make_certificates(pages)
    print(json.dumps(certificates, separators=(",", ":")))
