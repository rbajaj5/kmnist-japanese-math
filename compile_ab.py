"""AB -> binary CFG -> Greibach roles -> fixed rigid codewords.

A continuation K[X,A] climbs one or more left-child edges from X to A,
emitting the right siblings in bottom-up order. The grammar is built from
the lexicon alone. The annotated trees are only used afterward as tests.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

from rigid import role_block, role_length
from valency import S


class Compiler:
    def __init__(self, lexicon):
        self.lexicon = lexicon
        cats = set()

        def add(cat):
            if cat in cats:
                return
            cats.add(cat)
            if cat:
                add(cat[0][1])
                add(cat[1:])

        for types in lexicon.values():
            for cat in types:
                add(cat)
        # P -> Z B, in left-to-right surface order.
        rules = set()
        for cat in cats:
            if cat:
                direction, arg = cat[0]
                z, b = (cat, arg) if direction == "R" else (arg, cat)
                rules.add((cat[1:], z, b))
        self.rules = rules
        self.cats = cats

        # Transitive, NOT reflexive, closure. A cycle can give K[X,X].
        up = {x: set() for x in cats}
        for p, z, b in rules:
            up[z].add(p)
        for y in sorted(cats):
            for x in cats:
                if y in up[x]:
                    up[x].update(up[y])
        goals = {S} | {b for p, z, b in rules}
        pairs = sorted((x, a) for x in cats for a in up[x] if a in goals)
        self.cont = {pair: i+1 for i, pair in enumerate(pairs)}
        self._build_roles(goals)

    def _build_roles(self, goals):
        cats, rules = self.cats, self.rules
        # Nonterminal 0 denotes the fresh start. Other integers name K[X,A].
        # Each lexical role stores the RHS stack in reverse order.
        @lru_cache(None)
        def tails(x, a):
            choices = [()] if x == a else []
            if (x, a) in self.cont:
                choices.append((self.cont[x, a],))
            return choices

        self.by_type = defaultdict(set)
        for x in cats:
            self.by_type[x].update((0,) + q for q in tails(x, S))
        for p, z, b in rules:
            for a in goals:
                if (z, a) not in self.cont:
                    continue
                head = self.cont[z, a]
                for x in cats:
                    for first, rest in product(tails(x, b), tails(p, a)):
                        self.by_type[x].add((head,) + rest + first)
        tails.cache_clear()

    def roles(self, w):
        return sorted(set().union(*(self.by_type[x] for x in self.lexicon[w])))

    def codeword(self, w):
        """Letter (w,j) always has the single category returned at index j."""
        return role_block(self.roles(w), w)

    def verify_derivations(self, f, labels):
        """Check the compiled productions and their stack order on all parses."""
        def tree(i):
            a = (labels[i], i)
            for j in f.children[i]:
                b = tree(j)
                l, r = (b, a) if j < i else (a, b)
                rule = (a[0][1:], l[0], r[0])
                if rule not in self.rules:
                    raise AssertionError("missing binary rule")
                a = (rule[0], l, r)
            return a

        def spine(node):
            steps = []
            while len(node) == 3:
                p, z, b = node
                steps.append((p, z[0], b))
                node = z
            return node, steps[::-1]

        def expand(node, head, after=()):
            (cat, i), steps = spine(node)
            pending = (self.cont[cat, node[0]],) if steps else ()
            yield i, (head,) + after + pending
            for j, (p, z, right) in enumerate(steps):
                a = node[0]
                remain = (self.cont[p, a],) if j+1 < len(steps) else ()
                yield from expand(right, self.cont[z, a], remain)

        seen = 0
        for root, h in enumerate(f.parent):
            if h != -1:
                continue
            t = tree(root)
            stack = [0]
            for i, role in expand(t, 0):
                if i != seen or not stack or stack.pop() != role[0]:
                    raise AssertionError("wrong yield or nonterminal")
                if labels[i] not in self.lexicon[f.words[i]] or role not in self.by_type[labels[i]]:
                    raise AssertionError("missing lexical production")
                stack.extend(role[1:])
                seen += 1
            if stack or t[0] != S:
                raise AssertionError("incomplete derivation")
        if seen != len(f.words):
            raise AssertionError("missing tokens")
        return seen

    def report(self, f, labels, materialize=False):
        seen = self.verify_derivations(f, labels)
        frequencies = Counter(f.words)
        lengths, choices = {}, {}
        for w in self.lexicon:
            r = self.roles(w)
            if not r:
                raise ValueError("no production for an observed terminal")
            choices[w] = len(r)
            lengths[w] = role_length(r)
            if materialize and len(self.codeword(w)) != lengths[w]:
                raise AssertionError("block length mismatch")
        return dict(binary_nonterminals=len(self.cats), binary_rules=len(self.rules),
                    continuations=len(self.cont), gnf_productions=sum(choices.values()),
                    max_roles=max(choices.values()), verified_tokens=seen,
                    max_block=max(lengths.values()), alphabet=sum(lengths.values()),
                    encoded_tokens=sum(lengths[w]*frequencies[w] for w in lengths),
                    rigid_k=1)
