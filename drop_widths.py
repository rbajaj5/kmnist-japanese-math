"""Independently count prefix antichains directly from numeric dependency trees.

No grammar discovery is used here. Under the stated structure conversion these
are lower bounds. The cycle and equal-slot refinements are deliberately omitted.
"""
from collections import Counter, defaultdict


def _width(paths):
    # Extensions of a string follow it consecutively in lexicographic order.
    x = sorted(set(paths))
    return sum(i+1 == len(x) or not x[i+1].startswith(p) for i, p in enumerate(x))


def deletion_widths(pages, document_ids, order, groups=None):
    """Deleting a document removes all units with its ID.

    Supply optional groups as {group_name: list_of_document_ids_to_remove}.
    Inputs are expected to be structurally validated by the caller.
    """
    if len(pages) != len(document_ids) or order not in ("LR", "RL"):
        raise ValueError("bad document index or order")
    total = defaultdict(Counter)
    docs = defaultdict(Counter)
    for page, doc in zip(pages, document_ids):
        counts = docs[doc]
        for tree in page["trees"]:
            left, right = Counter(), Counter()
            for i, (_, parent) in enumerate(tree):
                if parent >= 0:
                    (left if i < parent else right)[parent] += 1
            for i, (w, parent) in enumerate(tree):
                a, b = "L" * left[i], "R" * right[i]
                path = (a+b if order == "LR" else b+a) + ("$" if parent < 0 else "")
                total[w][path] += 1
                counts[w, path] += 1

    ranks = Counter({w: _width(paths) for w, paths in total.items()}).most_common()

    def after(excluded):
        omitted = Counter()
        for name in set(excluded):
            if name not in docs:
                raise ValueError("unknown document")
            omitted.update(docs[name])
        best, winners = 0, []
        for w, width in ranks:
            if width < best:
                break
            size = _width(p for p, m in total[w].items() if m > omitted[w, p])
            if size > best:
                best, winners = size, []
            if size and size == best:
                winners.append(w)
        return [best, winners]

    return dict(full=after([]), by_document={d: after([d]) for d in docs},
                by_group={name: after(ids) for name, ids in (groups or {}).items()})
