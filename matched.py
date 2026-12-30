"""Random Japanese cue sets matched to the observed corpus frequencies."""
from collections import defaultdict
from random import Random

import triad
import valency as v

SLOTS = tuple(triad.CUES)
SEEDS = {"nearest": 82594, "band": 92594}
N = 10000
LIMITS = {"LR": 25, "RL": 26}


def pools(counts, scheme):
    """Pool per slot in the original 4, 6, 5 family order. Exclude all 15 cues."""
    if scheme not in SEEDS:
        raise ValueError("unknown scheme")
    eligible = sorted(w for w in counts if w not in SLOTS)
    result = []
    for cue in SLOTS:
        n = counts[cue]
        gap = (min(abs(counts[w] - n) for w in eligible)
               if scheme == "nearest" else n // 10)
        pool = [w for w in eligible if abs(counts[w] - n) <= gap]
        if not pool:
            raise ValueError("empty frequency stratum")
        result.append(pool)
    return result


def draws(counts, scheme, n=N):
    """Uniform ordered assignments conditional on distinct IDs and exact total."""
    choices = pools(counts, scheme)
    target = sum(counts[w] for w in SLOTS)
    rng = Random(SEEDS[scheme])
    for j in range(n):
        for _ in range(100000):
            ids = tuple(rng.choice(pool) for pool in choices)
            if sum(counts[w] for w in ids) == target and len(set(ids)) == len(SLOTS):
                yield ids
                break
        else:
            raise RuntimeError(f"no admissible draw at {j}")


def encode(x, ids, binary=False):
    """Independent full recoding for cases surviving the negative screen."""
    if len(ids) != len(SLOTS) or len(set(ids)) != len(SLOTS):
        raise ValueError("need 15 distinct forms")
    cues = {w: 1 if binary else triad.CUES[slot] for slot, w in zip(SLOTS, ids)}
    return x.split([m for t in x.trees for m in triad.flags(t, 8, cues)])


def path_width(paths):
    """After sorting unique demands a strict prefix has a successor extending it."""
    ps = sorted(paths)
    return len(ps) - sum(b.startswith(a) for a, b in zip(ps, ps[1:]))


class Screen:
    """Prove joint failures using just the unmarked occurrences of a single form.

    A bit indexes an occurrence, not a form. At each selected position we
    precompute which surrounding word IDs can switch on a tag. The union
    of those bitsets is the exact set of marked positions for either code.
    """
    def __init__(self, x, forests):
        self.groups = []
        needed = set()
        for side, f in forests.items():
            if f.words != x.words:
                raise ValueError("misaligned forest")
            for w, indices in f.occurrences.items():
                if len(indices) <= LIMITS[side]:
                    continue
                width = len(v.maxima({v.demand(f, i) for i in indices}))
                if width > LIMITS[side]:
                    self.groups.append((side, w))
                    needed.add(w)
        self.groups.sort(key=lambda p: (p[0], p[1]))
        hits = defaultdict(int)
        bits = {}
        offset = 0
        for tree in x.trees:
            for i, w in enumerate(tree):
                if w not in needed:
                    continue
                bit = 1 << len(bits)
                bits[offset+i] = bit
                for neighbor in tree[max(0, i-8):i] + tree[i+1:i+9]:
                    hits[neighbor] |= bit
            offset += len(tree)
        self.hits = dict(hits)
        self.demands = {}
        for side, w in self.groups:
            f = forests[side]
            masks = defaultdict(int)
            for i in f.occurrences[w]:
                masks[v.demand(f, i)] |= bits[i]
            self.demands[side, w] = dict(masks)

    def reject(self, ids):
        """Return one sufficient lower bound, or None to require a full fit."""
        marked = 0
        for w in ids:
            marked |= self.hits.get(w, 0)
        keep = ~marked
        for side, w in self.groups:
            width = path_width(p for p, mask in self.demands[side, w].items() if mask & keep)
            if width > LIMITS[side]:
                return side, w, width
        return None


def extra_lower(f):
    """Check a width-plus-two obstruction for もの in draw band-8606 (LR).

    Global positions refer to unchanged tree order. Assume a budget of 25.
    A form with 25 maximal demands must spend one category on each. For its
    occurrence with demand d, the suffix of any maximal extension of d
    constrains the result after consuming the children.
    """
    def paths(w):
        return v.maxima({v.demand(f, j) for j in f.occurrences[w]})

    def suffixes(i):
        maximal = paths(f.words[i])
        if len(maximal) != 25:
            raise ValueError("child form is not saturated")
        return sorted(p[len(f.path[i]):] for p in maximal
                      if p.startswith(v.demand(f, i)))

    w = 8 * 209  # unmarked もの
    maximal = paths(w)
    if len(maximal) != 24 or not {"LR$", "LLR$"}.issubset(maximal):
        raise ValueError("unexpected parent width")
    roots = (4470, 28800, 53344, 14171, 22133)
    if any(f.words[i] != w or v.demand(f, i) != p
           for i, p in zip(roots, ["LR$"] * 3 + ["LLR$"] * 2)):
        raise ValueError("wrong witness roots")
    a, b, c, d, e = (f.children[i][0] for i in roots)
    # For the three LR$ roots, a common first argument would need length
    # in {0, >=4}, {0, 2}, and {>=1}. Thus LR$ costs two categories.
    if [suffixes(j) for j in (a, b, c)] != [
            ["$", "RRRR"], ["$", "RR$"], ["R$", "RR$", "RRR"]]:
        raise ValueError("first argument constraints changed")
    # Every remaining maximal path, including LLR$, has just one type left.
    # The two LLR$ roots therefore agree on their first argument type.
    if suffixes(d) != ["R$"] or f.words[e] != w or v.demand(f, e) != "LRR":
        raise ValueError("nested argument constraints changed")
    # After LRR the nested occurrence must have R$ left. Its full path
    # LRRR$ cannot fit any category already allocated to a maximal demand.
    required = f.path[e] + "R$"
    if any(required.startswith(p) or p.startswith(required) for p in maximal):
        raise ValueError("missing spine conflict")
    return 26
