"""Construct upper certificates by lexical unification on fixed structures.

Discovery is heuristic. A returned certificate is independently checkable by
reconstructing all applications, and failure says nothing about the minimum.
"""
from collections import defaultdict
import json
import random

from valency import S, demand, maxima
from prefix_bounds import strengthened


class _Clash(Exception):
    pass


class _Terms:
    """Residuals are variables (positive IDs), an atom S, or (side, arg, rest)."""
    def __init__(self, f, bound):
        self.f = f
        self.env = {}
        self.trail = []
        self.heads = {}
        # Fewer than k+1 occurrences can never violate the target.
        self.constrained = {w: occ for w, occ in f.occurrences.items() if len(occ) > bound}
        for occ in self.constrained.values():
            for i in occ:
                term = S if f.parent[i] < 0 else i+1
                for j, side in reversed(list(zip(f.children[i], f.path[i]))):
                    term = (side, j+1, term)
                self.heads[i] = term

    def resolve(self, t):
        while isinstance(t, int) and t in self.env:
            t = self.env[t]
        return t

    def occurs(self, var, t):
        t = self.resolve(t)
        if isinstance(t, int):
            return t == var
        return bool(t) and (self.occurs(var, t[1]) or self.occurs(var, t[2]))

    def unify(self, a, b):
        pending = [(a, b)]
        while pending:
            x, y = pending.pop()
            x, y = self.resolve(x), self.resolve(y)
            if x == y:
                continue
            if isinstance(y, int):
                x, y = y, x
            if isinstance(x, int):
                if self.occurs(x, y):
                    raise _Clash()
                self.env[x] = y
                self.trail.append(x)
                continue
            if not x or not y or x[0] != y[0]:
                raise _Clash()
            pending.append((x[1], y[1]))
            pending.append((x[2], y[2]))

    def rollback(self, n):
        while len(self.trail) > n:
            del self.env[self.trail.pop()]

    def value(self, t):
        """Evaluate with all free variables set to S, without binding them."""
        t = self.resolve(t)
        if not t or isinstance(t, int):
            return S
        return ((t[0], self.value(t[1])),) + self.value(t[2])

    def merge(self, ids):
        head = self.heads[ids[0]]
        for i in ids[1:]:
            self.unify(head, self.heads[i])

    def buckets(self, w):
        out = defaultdict(list)
        for i in self.constrained[w]:
            out[self.value(self.heads[i])].append(i)
        return out

    def certificate(self):
        return json.loads(json.dumps([(i-1, v) for i in sorted(self.env)
                                      if (v := self.value(i))]))

    def forced(self, k):
        f = self.f
        # At equality each unique extension has a single compulsory type.
        for occ in self.constrained.values():
            paths = maxima({demand(f, i) for i in occ})
            if len(paths) > k:
                raise _Clash()
            if len(paths) < k:
                continue
            unique = defaultdict(list)
            for i in occ:
                matches = [p for p in paths if p.startswith(demand(f, i))]
                if len(matches) == 1:
                    unique[matches[0]].append(i)
            for ids in unique.values():
                self.merge(ids)


def _moves(f, buckets, pressure, trial, rng):
    """Rank prospective merges. These scores are only search heuristics."""
    moves = []
    for x, a in buckets.items():
        # Extending a result risks introducing one more category at its parent.
        parent_cost = sum(pressure.get(f.words[f.parent[i]], 0)
                          for i in a if f.parent[i] >= 0)
        for y, b in buckets.items():
            if (len(x), a[0]) >= (len(y), b[0]):
                continue
            if any(l[0] != r[0] for l, r in zip(x, y)):
                continue
            gap = len(y) - len(x)
            if trial % 3 == 2:
                cost = len(a) * (1 + gap)
            else:
                cost = len(a) * 0.33 + parent_cost * 10 + gap
                for l, r in zip(x, y):
                    if l[1] != r[1]:
                        cost += 3 * (len(a)+len(b))
                if trial:
                    cost *= rng.uniform(0.3, 1.9)
            moves.append(((cost, rng.random()), a, b))
    return sorted(moves)


def _shrink(terms, word, buckets, pressure, trial, rng):
    """Keep one local improvement or roll back every speculative binding."""
    for _, a, b in _moves(terms.f, buckets, pressure, trial, rng):
        mark = len(terms.trail)
        try:
            terms.merge(a+b)
            new = terms.buckets(word)
            if len(new) >= len(buckets):
                # The assignment may have split another group. Try to
                # preserve all old group equalities at this form too.
                for group in buckets.values():
                    terms.merge(group)
                new = terms.buckets(word)
            if len(new) < len(buckets):
                return new
        except _Clash:
            pass
        terms.rollback(mark)
    return None


def search(f, k, seed=42594, attempts=90, steps=500):
    """Try to attain k. Return a sparse list of residuals or None.

    Each restart begins with just the forced equalities. A local merge can
    change other forms, so the final pass always checks all frequent forms.
    """
    if k < 0:
        raise ValueError("negative category budget")
    terms = _Terms(f, k)
    rng = random.Random(seed)
    try:
        terms.forced(k)
    except _Clash:
        return None
    start = len(terms.trail)
    for trial in range(attempts):
        terms.rollback(start)
        remaining = steps
        while remaining >= 0:
            bad, pressure = [], {}
            for w in terms.constrained:
                size = len(terms.buckets(w))
                pressure[w] = (1 + max(size - k, 0)) / max(k+1-size, 1)
                if size > k:
                    bad.append((size, w))
            if not bad:
                return terms.certificate()
            if remaining == 0:
                break
            bad.sort(key=lambda p: -p[0])
            if trial:
                rng.shuffle(bad)
            for _, w in bad:
                buckets = terms.buckets(w)
                while len(buckets) > k and remaining > 0:
                    remaining -= 1
                    buckets = _shrink(terms, w, buckets, pressure, trial, rng)
                    if buckets is None:
                        remaining = -1
                        break
                if remaining <= 0:
                    break
    return None


def discover(f):
    return search(f, strengthened(f)["k"])
