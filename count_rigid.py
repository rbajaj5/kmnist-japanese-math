"""Count the original LR rigid code without enumerating every production."""
from collections import Counter, defaultdict

from compile_ab import Compiler
from valency import S


class Roles:
    """Store short roles literally and group triples by their last component."""
    def __init__(self):
        self.short = set()
        self.triples = {}

    def __contains__(self, role):
        return (role in self.short if len(role) < 3
                else role[:2] in self.triples.get(role[-1], ()))

    def __iter__(self):
        yield from self.short
        for last, group in self.triples.items():
            for pair in group:
                yield pair + (last,)


class CountedCompiler(Compiler):
    """Same binary closure, continuations, ordered roles and stack verifier."""
    def _build_roles(self, goals):
        self.by_type = {x: Roles() for x in self.cats}
        self.by_type[S].short.add((0,))
        targets = defaultdict(dict)
        for (x, a), c in self.cont.items():
            targets[a][x] = c
            if a == S:
                self.by_type[x].short.add((0, c))
        # A continuation head identifies (Z,A). A nonempty rest
        # identifies (P,A). A nonempty first identifies (X,B).
        groups = defaultdict(set)
        for p, z, b in self.rules:
            if (z, p) in self.cont:
                head = self.cont[z, p]  # A=P, empty rest
                self.by_type[b].short.add((head,))
                for x, first in targets[b].items():
                    self.by_type[x].short.add((head, first))
            for a in goals:
                if (z, a) in self.cont and (p, a) in self.cont:
                    pair = (self.cont[z, a], self.cont[p, a])
                    self.by_type[b].short.add(pair)  # X=B, empty first
                    groups[b].add(pair)
        self.ends = {}
        for b, group in groups.items():
            lo, hi = min(group), max(group)
            for x, first in targets[b].items():
                self.by_type[x].triples[first] = group
                self.ends[first] = (lo + (first,), hi + (first,))

    def roles(self, w):
        return sorted({r for x in self.lexicon[w] for r in self.by_type[x]})

    def size(self, types):
        short = set()
        triples = 0
        extrema = []
        for x in types:
            roles = self.by_type[x]
            short.update(roles.short)
            for last, group in roles.triples.items():
                # last uniquely determines X, so no two types overlap here.
                triples += len(group)
                extrema.extend(self.ends[last])
        count = len(short) + triples
        if not count:
            raise ValueError("no role for an observed word")
        extrema.extend(short)
        mass = sum(map(len, short)) + 3*triples
        length = 3 + 30*(count-1) + 4*mass - 2*(len(min(extrema))+len(max(extrema)))
        return count, length

    def report(self, f, labels):
        verified = self.verify_derivations(f, labels)
        frequencies = Counter(f.words)
        cache, counts, lengths = {}, {}, {}
        for w, types in self.lexicon.items():
            key = frozenset(types)
            if key not in cache:
                cache[key] = self.size(types)
            counts[w], lengths[w] = cache[key]
        return dict(binary_nonterminals=len(self.cats), binary_rules=len(self.rules),
                    continuations=len(self.cont), gnf_productions=sum(counts.values()),
                    max_roles=max(counts.values()), verified_tokens=verified,
                    max_block=max(lengths.values()), alphabet=sum(lengths.values()),
                    encoded_tokens=sum(lengths[w]*frequencies[w] for w in lengths),
                    rigid_k=1)
