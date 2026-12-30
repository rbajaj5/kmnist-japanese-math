"""Fixed homomorphic recoding of Greibach grammars, using Python 3.10+.

Specialization of Vishnikin and Okhotin (2025), arXiv:2505.14559, Sections 3–4.
An input symbol has a fixed block of fresh output letters, one per block
position. The tuple from role_block lists their unique categories. No
occurrence tag, partner, or choice of a successful parse enters a block.

For the pair specialization, the grammar for rectangle i is S -> x Q_i and Q_i -> y for all x on the
left and y on the right. The two terminal alphabets are disjoint. This
is Greibach normal form, with lexical roles S/Q_i and Q_i. Lemma 5 gives
w in L iff h(w) reduces to phi(S) = S/S for every nonempty input string.
The target is a category, as allowed by Definition 2. The empty string
cannot reduce and all codewords are nonempty. The chart gives a second,
direct finite check of both directions on the full left-by-right grid.
"""

from collections import Counter, defaultdict, deque
from functools import lru_cache


def div(a, b):
    return ("/", a, b)


def back(b, a):
    return ("\\", b, a)


def phi_atom(a):
    return div(a, a)


GOAL = phi_atom("S")
ELL, END = ("sentinel", "ell"), ("sentinel", "r")


def _phi(role):
    """Lift the raw role p, p/q or (p/q)/s by Definition 6."""
    result = phi_atom(role[0])
    for atom in role[1:]:
        result = div(result, phi_atom(atom))
    return result


def _psi(role):
    return back(ELL, div(_phi(role), END))


def _switch(a, b, scope):
    """Adjacent-choice gadget u(A,B), specializing Lemmas 2 and 3."""
    t, k1, k2, k3, k4, o1, o2, o3, o4 = (
        ("aux", scope, j) for j in range(9))
    T, A, B = phi_atom(t), _phi(a), _phi(b)
    p = a[0]
    if len(a) == 1:
        x = [div(A, T), T, t, back(t, p), back(p, T)]
    elif len(a) == 2:
        q = a[1]
        x = [div(A, T), T, t, back(t, phi_atom(q)), q, back(q, p), back(p, T)]
    else:
        q, s = a[1:]
        x = [div(A, T), T, t, back(t, phi_atom(s)), s, back(s, phi_atom(q)),
             q, back(q, p), back(p, T)]
    p = b[0]
    if len(b) == 1:
        y = [div(T, B), B, p, back(p, t), back(t, B)]
    elif len(b) == 2:
        q = b[1]
        y = [div(T, B), B, phi_atom(q), q, back(q, p), back(p, t), back(t, B)]
    else:
        q, s = b[1:]
        y = [div(T, B), B, phi_atom(s), s, back(s, phi_atom(q)), q,
             back(q, p), back(p, t), back(t, B)]
    z = [div(A, k1), div(k1, T), *x, back(A, k2), back(k2, div(T, k3)),
         div(k3, B), *y, back(T, k4), back(k4, B)]
    ar, br = div(A, END), div(B, END)
    zprime = [div(ar, br), div(A, o1), div(o1, B), *z,
              back(A, o2), back(o2, br), END, back(A, br)]
    pa, pb = _psi(a), _psi(b)
    return [div(pa, br), ELL, div(pa, o3), div(o3, br), *zprime,
            back(ar, o4), back(o4, br), back(pa, pb)]


def block(side, ids, name):
    """Return h(a) in category notation, given the symbol's fixed role order.

    For d >= 1 roles, length is 3 + (d-1)*38 on the left, 3 + (d-1)*34
    on the right. Each additional switch uses 35 or 31 categories and
    three more connecting positions. A dead symbol uses one fresh atom.
    """
    ids = tuple(ids)
    if side not in ("L", "R") or len(set(ids)) != len(ids):
        raise ValueError("use a side L/R and distinct rectangle IDs")
    roles = [(("Q", i),) if side == "R" else ("S", ("Q", i)) for i in ids]
    return role_block(roles, (side, name))


def _validate(roles):
    """Check the distinct, ordered lexical roles required by Lemma 4."""
    reserved = {"/", "\\", "join", "aux", "dead", "sentinel"}
    seen = set()
    for role in roles:
        if not isinstance(role, tuple) or not (1 <= len(role) <= 3):
            raise ValueError("use tuples (p,), (p,q) or (p,q,s)")
        for atom in role:
            if isinstance(atom, tuple) and (not atom or atom[0] in reserved):
                raise ValueError("atom name collides with internal category syntax")
        if role in seen:
            raise ValueError("duplicate lexical role")
        seen.add(role)
        yield role


def role_length(roles):
    """Exact size without constructing categories, switches or a codeword.

    A switch x + y + 21 has length 27 + 2*(len(a)+len(b)).
    Including the extra three connector slots, each adjacent pair adds
    30 + 2*(len(a)+len(b)) to the three slots for a singleton. Role
    order can affect the length if the tuple sizes differ.
    """
    total = 1
    prev = None
    for role in _validate(roles):
        total = 3 if prev is None else total + 30 + 2*(len(prev)+len(role))
        prev = role
    return total


def role_block(roles, name):
    """Fixed category word h(name) for ordered Greibach lexical roles.

    For productions p -> a, p -> a q, p -> a s q, use (p,), (p,q),
    (p,q,s) respectively. The last type is (p/q)/s and consumes s FIRST.
    Use one hashable name per surface symbol, with one fixed list of
    distinct tuples per name. Atoms may be strings, integers or hashable
    nonempty tuples without a reserved first tag (see _validate).
    Letter (name, j) receives the j-th category, indexed from zero.
    """
    scope = name
    hash(scope)
    roles = list(_validate(roles))
    if not roles:
        # An isolated terminal has no production. Give it an inert fresh atom.
        return (("dead", scope),)
    psi = [_psi(role) for role in roles]
    if len(roles) == 1:
        return (ELL, psi[0], END)
    # Lemma 4. Use zero-based indices for auxiliary atoms.
    e = [("join", scope, i) for i in range(2 * len(roles) - 2)]
    out = [ELL, div(psi[0], e[0]), div(e[0], psi[1])]
    for i in range(1, len(roles)):
        out.extend(_switch(roles[i-1], roles[i], (scope, i)))
        out.append(back(psi[i-1], e[2*i-1]))
        finish = back(e[2*i-1], psi[i])
        if i == len(roles)-1:
            out.append(finish)
        else:
            out.extend([div(finish, e[2*i]), div(e[2*i], psi[i+1])])
    out.append(END)
    return tuple(out)


def reductions(sequence):
    """Every possible full-span AB result by sparse binary chart closure.

    Each fact (i,j,a) records a reduction over [i,j). Joining adjacent
    compatible facts creates only valid reductions. Both insertion orders
    are covered, so induction on the last rule gives completeness.
    """
    found = set()
    begin, end = defaultdict(list), defaultdict(list)
    need_right, need_left = defaultdict(list), defaultdict(list)
    queue = deque((i, i+1, a) for i, a in enumerate(sequence))
    while queue:
        i, j, a = queue.popleft()
        if (i, j, a) in found:
            continue
        found.add((i, j, a))
        begin[i, a].append(j)
        end[j, a].append(i)
        # New span serves as an argument of a known functor.
        for start, result in need_right.get((i, a), ()):
            queue.append((start, j, result))
        for stop, result in need_left.get((j, a), ()):
            queue.append((i, stop, result))
        # New span serves as a functor over a known argument.
        if isinstance(a, tuple) and a[0] == "/":
            _, result, arg = a
            need_right[j, arg].append((i, result))
            for stop in begin.get((j, arg), ()):
                queue.append((i, stop, result))
        elif isinstance(a, tuple) and a[0] == "\\":
            _, arg, result = a
            need_left[i, arg].append((j, result))
            for start in end.get((i, arg), ()):
                queue.append((start, j, result))
    return {a for i, j, a in found if i == 0 and j == len(sequence)}


def _canonical(left, right):
    # Renaming Q atoms bijectively preserves both reduction rules. Retain
    # within-block role order and every cross-block equality of Q names.
    numbers = {}

    def rename(ids):
        return tuple(numbers.setdefault(i, len(numbers)) for i in ids)

    return rename(left), rename(right)


@lru_cache(maxsize=256)
def _accept(left, right):
    return GOAL in reductions(block("L", left, "x") + block("R", right, "y"))


def certify(left, right, edges):
    """Test every pair, grouping only by bijective primitive renaming.

    left and right map terminals to incident integer rectangle IDs.
    Left and right terminals are separate sorts. Edges are pairs (x,y).
    """
    left = {x: tuple(sorted(ids)) for x, ids in left.items()}
    right = {y: tuple(sorted(ids)) for y, ids in right.items()}
    edges = set(edges)
    if any(x not in left or y not in right for x, y in edges):
        raise ValueError("edge outside the two alphabets")
    lengths = {}
    hist = {}
    for side, lex in (("L", left), ("R", right)):
        hist[side] = Counter()
        for name, ids in lex.items():
            size = len(block(side, ids, name))
            lengths[side, name] = size
            hist[side][size] += 1
    checked = {}
    for x, u in left.items():
        for y, v in right.items():
            key = _canonical(u, v)
            if key not in checked:
                checked[key] = _accept(*key)
            if checked[key] != ((x, y) in edges) or checked[key] != bool(set(u) & set(v)):
                raise AssertionError("edge, incidence or rigid chart mismatch")
    total = len(left)*len(right)
    return {"surface_pairs": total, "positive_pairs": len(edges),
            "negative_pairs": total-len(edges), "chart_patterns": len(checked),
            "rigid_k": int(bool(lengths)), "output_alphabet": sum(lengths.values()),
            "block_length_histogram": {side: {str(k): v for k, v in sorted(c.items())}
                                       for side, c in hist.items()},
            "encoded_positions_distinct_edges": sum(
                lengths["L", x]+lengths["R", y] for x, y in edges)}
