"""Count a necessary condition over the entire nearest-frequency control space.

Inputs are the public numeric trees and Japanese cue IDs only. The result is an upper bound on the
number of draws meeting both thresholds, not a count of successful grammars.
"""

from collections import Counter, defaultdict
from math import prod
import json

from triad import CUES, Inputs
import valency as v


def nearest_pools(counts):
    """Uniform independent slots are valid because the nearest pools are disjoint."""
    others = {w: n for w, n in counts.items() if w not in CUES}
    pools = []
    for target in CUES:
        distance = min(abs(n - counts[target]) for n in others.values())
        pools.append(sorted(w for w, n in others.items()
                            if abs(n - counts[target]) == distance))
    if len(set().union(*pools)) != sum(map(len, pools)):
        raise ValueError("control slots overlap")
    if any(len({counts[w] for w in p}) != 1 for p in pools):
        raise ValueError("different counts within a nearest pool")
    if sum(counts[p[0]] for p in pools) != sum(counts[w] for w in CUES):
        raise ValueError("nearest pools fail the exact total condition")
    return pools


def constraints(x, pools):
    """Find exclusive demand classes that must disappear from zero-mask forms."""
    fixed = {p[0] for p in pools if len(p) == 1}
    eligible = set().union(*pools) - fixed
    # A fixed neighbor removes this occurrence from consideration. Every other
    # occurrence has the listed possible triggers among the nonconstant slots.
    candidates = []
    for t in x.trees:
        for i in range(len(t)):
            context = set(t[max(i-8, 0):i] + t[i+1:i+9])
            candidates.append(None if context & fixed else context & eligible)
    covers = defaultdict(int)
    requirements = []
    next_bit = 1
    for order, limit in (("LR", 25), ("RL", 26)):
        f = v.forest(x.pages, order)
        for word, ids in f.occurrences.items():
            if len(ids) <= limit:
                continue
            groups = defaultdict(list)
            for i in ids:
                if candidates[i] is not None:
                    groups[v.demand(f, i)].append(candidates[i])
            maximal = v.maxima(set(groups))
            if len(maximal) <= limit:
                continue
            if len(maximal) != limit + 1:
                raise ValueError("require a one-unit excess for this count")
            # Put an observed demand in class p if p is its only possible
            # maximal extension. Demands in distinct classes are incomparable.
            # Each class includes p itself. If the excess width is exactly one,
            # losing a class is also sufficient for this zero-mask width test:
            # every remaining demand then extends to some other maximal path.
            exclusive = defaultdict(list)
            for d, slots in groups.items():
                extensions = [p for p in maximal if p.startswith(d)]
                if len(extensions) == 1:
                    exclusive[extensions[0]].extend(slots)
            disappear = []
            for path in maximal:
                if not all(exclusive[path]):
                    continue  # at least one position has no eligible neighbor
                bits = 0
                for neighbors in exclusive[path]:
                    bits |= next_bit
                    for w in neighbors:
                        covers[w] |= next_bit
                    next_bit <<= 1
                disappear.append(bits)
            requirements.append((order, word, len(maximal), limit, disappear))
    return covers, requirements


def count(x):
    pools = nearest_pools(x.counts)
    covers, requirements = constraints(x, pools)
    total = prod(map(len, pools))
    states = Counter({0: 1})
    for pool in pools:
        # One word is selected per slot. Keep the multiplicity of words with
        # identical coverage, including those that cover no relevant position.
        choices = Counter(covers[w] for w in pool)
        updated = Counter()
        for mask, n in states.items():
            for extra, m in choices.items():
                updated[mask | extra] += n * m
        states = updated
    if sum(states.values()) != total:
        raise ValueError("population mismatch")
    result = dict(population=total, coverage_states=len(states), filters=[])
    for order, word, width, limit, disappear in requirements:
        states = {mask: n for mask, n in states.items()
                  if sum((mask & bits) == bits for bits in disappear) >= width - limit}
        result["filters"].append(dict(order=order, form_id=word, width=width,
                                      removable_candidates=len(disappear),
                                      survivors=sum(states.values())))
    result["joint_upper"] = sum(states.values())
    return result


if __name__ == "__main__":
    print(json.dumps(count(Inputs()), indent=2))
