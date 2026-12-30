"""Incremental lower witnesses and all-S upper bounds for fixed trees."""
from collections import defaultdict

from valency import demand, maxima


def _compatible(a, r, b, s):
    """Necessary conditions for equal results after r and s applications."""
    if a == b:
        # The same finite type cannot equal a strict result suffix of itself.
        return r == s
    # Different types can agree only if their required suffixes nest.
    x, y = a[r:], b[s:]
    return x.startswith(y) or y.startswith(x)


def _obstruction(f, paths, pairs, slots):
    """Inspect same-form parent-child pairs in the supplied prefix only.

    At the prefix-width bound, each maximal path names exactly one type.
    When the parent has one possible type T, its j-th child cannot also
    use T if that child consumes r <= j arguments. The child's result would
    strictly contain itself. Two occurrences forced to T must also receive
    identical results at argument j. A failure of either necessary condition
    proves a one-unit improvement. The improvements are never added twice.
    """
    by_slot = defaultdict(list)
    conflict = None
    for i, child, j in pairs:
        matches = [p for p in paths if p.startswith(demand(f, i))]
        if len(matches) != 1:
            continue
        parent = matches[0]
        r = len(f.path[child])
        choices = [p for p in paths if p.startswith(demand(f, child))
                   and not (p == parent and r <= j)]
        if not choices:
            return [i, child, j], None
        if not slots or conflict:
            continue
        info = dict(head=i, child=child, consumed=r, choices=choices)
        for other in by_slot[parent, j]:
            if not any(_compatible(p, r, q, other["consumed"])
                       for p in choices for q in other["choices"]):
                conflict = dict(parent=parent, slot=j, first=other, second=info)
                break
        by_slot[parent, j].append(info)
    return None, conflict


def prefix_bounds(f, sizes, slots=False):
    """Yield (lower witness, all-S upper bound) per complete page.

    Pass page token counts in their original order. Default lower witnesses
    agree with valency.lower. Set slots=True to check equal argument slots.

    Bounds are monotone. Each earlier maximal demand keeps at least one
    distinct extension. When their count stays fixed, each keeps exactly one,
    so a prior incompatibility persists. New paths or new same-form pairs
    trigger recomputation for just that form.
    """
    shapes = defaultdict(set)
    demands = defaultdict(set)
    pairs = defaultdict(list)
    rank = {w: j for j, w in enumerate(f.occurrences)}
    best = {"k": 0}
    best_key = (0, 0, 0)
    upper = start = 0
    for size in sizes:
        stop = start + size
        if size < 0 or stop > len(f.words):
            raise ValueError("bad page size")
        dirty = set()
        for i in range(start, stop):
            if f.parent[i] >= 0 and not start <= f.parent[i] < stop:
                raise ValueError("a page boundary cuts a tree")
            w = f.words[i]
            shapes[w].add(f.path[i])
            upper = max(upper, len(shapes[w]))
            d = demand(f, i)
            if d not in demands[w]:
                demands[w].add(d)
                dirty.add(w)
            for j, child in enumerate(f.children[i]):
                if f.words[child] == w and (slots or len(f.path[child]) <= j):
                    pairs[w].append((i, child, j))
                    dirty.add(w)
        for w in dirty:
            paths = maxima(demands[w])
            if len(paths) + bool(pairs[w]) < best["k"]:
                continue
            cycle, extra = _obstruction(f, paths, pairs[w], slots)
            k = len(paths) + int(bool(cycle or extra))
            # Prefer the original lower bound and then first appearance.
            key = (k, int(extra is None), -rank[w])
            if key >= best_key:
                best = dict(k=k, word=w, maximal_paths=paths, cycle=cycle)
                if extra:
                    best["slot_conflict"] = extra
                best_key = key
        yield best, upper
        start = stop
    if start != len(f.words):
        raise ValueError("unconsumed tokens")


def strengthened(f, lb=None):
    """Apply the equal-slot check on a complete forest."""
    witness, _ = next(prefix_bounds(f, [len(f.words)], slots=True))
    return witness if lb is None or witness["k"] > lb["k"] else lb
