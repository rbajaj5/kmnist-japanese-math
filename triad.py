"""Recode the fixed Japanese trees. No dependency labels enter the context rules."""
from collections import Counter, defaultdict
from dataclasses import replace
import hashlib
import random

from growth import corpus


# First member of each row is the literal substitution. Other members are
# exploratory neighborhood cues, not translations or annotated word senses.
GROUPS = {
    "lakṣaṇa": {206: "定義", 1747: "定める", 725: "特徴", 687: "呼ぶ"},
    "viprakarṣa": {1404: "距離", 468: "分離", 5239: "隔たり", 3941: "乖離",
                   1006: "違い", 350: "区別"},
    "ānurūpya": {249: "対応", 105: "一致", 379: "類似", 143: "同型", 115: "写像"},
}
DIRECT = {next(iter(group)): name for name, group in GROUPS.items()}
POOLED = {w: name for name, group in GROUPS.items() for w in group}
CUES = {w: 1 << bit for bit, group in enumerate(GROUPS.values()) for w in group}
FOLLOWERS = {207: "さ", 15: "し", 32: "する", 674: "すれ", 572: "せ",
             139: "でき", 49: "できる", 110: "しよう"}
FORMS = {**{w: s for group in GROUPS.values() for w, s in group.items()},
         **FOLLOWERS, 47: "なる"}
TRIALS = 99
SEED = 42594


def flags(words, radius, cues=CUES):
    """Use only neighboring retained surface IDs within this one tree."""
    if radius < 0:
        raise ValueError("negative radius")
    bits = [cues.get(w, 0) for w in words]
    for i in range(len(words)):
        value = 0
        for j in range(max(0, i-radius), min(len(words), i+radius+1)):
            if j != i:
                value |= bits[j]
        yield value


def permute(tags, blocks, seed):
    """Fisher-Yates on full masks, never independent bits. Stable RNG.random()."""
    rng = random.Random(seed)
    out = tags.copy()
    for indices in blocks:
        for i in range(len(indices)-1, 0, -1):
            a, b = indices[i], indices[int(rng.random() * (i+1))]
            out[a], out[b] = out[b], out[a]
    return out


def relabel(f, words):
    """Keep positions, roots, dependents and every application unchanged."""
    if len(words) != len(f.words):
        raise ValueError("length changed")
    occ = defaultdict(list)
    for i, w in enumerate(words):
        occ[w].append(i)
    return replace(f, words=words, occurrences=dict(occ))


def digest(words):
    # Numeric output symbols and Sanskrit names have disjoint representations.
    return hashlib.sha256(" ".join(map(str, words)).encode("utf-8")).hexdigest()


class Inputs:
    def __init__(self):
        pages, units = corpus()
        self.pages = pages[:463]
        self.trees = [[w for w, h in t] for p in self.pages for t in p["trees"]]
        self.words = [w for tree in self.trees for w in tree]
        self.sources = [u["source"] for p, u in zip(self.pages, units)
                        for t in p["trees"] for _ in t]
        if (len(set(self.sources)), len(self.trees), len(self.words), len(set(self.words))) != (
                71, 7666, 133706, 5701):
            raise ValueError("different primary corpus")
        self.counts = Counter(self.words)
        self.masks = {r: [m for t in self.trees for m in flags(t, r)] for r in (4, 8, 16)}
        literal = {w: CUES[w] for w in DIRECT}
        self.narrow = [m for t in self.trees for m in flags(t, 8, literal)]
        self.follow = [int(w in DIRECT and j+1 < len(t) and t[j+1] in FOLLOWERS)
                       for t in self.trees for j, w in enumerate(t)]
        self.blocks = {}
        for name in ("global", "source"):
            groups = defaultdict(list)
            for i, w in enumerate(self.words):
                key = w if name == "global" else (w, self.sources[i])
                groups[key].append(i)
            self.blocks[name] = [ids for ids in groups.values()
                                 if len({self.masks[8][i] for i in ids}) > 1]

    def conditions(self):
        yield "original", self.words
        yield "rename", [DIRECT.get(w, w) for w in self.words]
        yield "pool", [POOLED.get(w, w) for w in self.words]
        # A pair (form ID, mask) is encoded by 8*ID + mask. Decoding
        # the original is integer division by 8 in every split condition.
        yield "targets", self.split([m if w in DIRECT else 0
                                     for w, m in zip(self.words, self.masks[8])])
        yield "followers", self.split(self.follow)
        yield "literal8", self.split(self.narrow)
        yield "any8", self.split([int(m != 0) for m in self.masks[8]])
        for r, tags in self.masks.items():
            yield "window"+str(r), self.split(tags)
        for bits in range(1, 7):
            subset = "".join(c for j, c in enumerate("LVA") if bits & (1 << j))
            yield subset, self.split([m & bits for m in self.masks[8]])

    def split(self, tags):
        if len(tags) != len(self.words) or any(not 0 <= m < 8 for m in tags):
            raise ValueError("invalid masks")
        return [8*w+m for w, m in zip(self.words, tags)]

    def shuffle(self, name, trial):
        seed = SEED + trial + (10000 if name == "source" else 0)
        return self.split(permute(self.masks[8], self.blocks[name], seed))

    def summary(self):
        counts = Counter(self.masks[8])
        by_form = {}
        for w in DIRECT:
            ms = Counter(m for x, m in zip(self.words, self.masks[8]) if w == x)
            by_form[FORMS[w]] = [ms[i] for i in range(8)]
        return dict(sources=len(set(self.sources)), units=len(self.pages),
                    trees=len(self.trees), tokens=len(self.words), forms=len(self.counts),
                    form_counts={word: self.counts[w] for w, word in FORMS.items()},
                    masks=[counts[i] for i in range(8)], target_masks=by_form,
                    movable={g: sum(map(len, blocks)) for g, blocks in self.blocks.items()})
