"""Quick check of the published endpoint and the effect of non-research posts."""
from collections import Counter

from growth import load, corpus, checks
import valency as v

# Category 研究関連の現状報告 in the Rakuten archive, IDs from corpus.json.
RESEARCH = {"blog20", "blog24", "blog29", "blog33"}


def run():
    pages, units = corpus()
    proofs = load("corpus_proofs.json.gz")
    extra = load("research_proofs.json")
    for order, word in [("LR", 206), ("RL", 249)]:
        f = v.forest(pages[:463], order)
        checks(f, proofs[order+"463"], 28)
        # Recompute the incompatible directions for this form from raw
        # parent indices, independently of valency.lower and its paths.
        demands = {}
        for page, unit in zip(pages[:463], units[:463]):
            for tree_id, tree in enumerate(page["trees"]):
                for i, (w, h) in enumerate(tree):
                    if w != word:
                        continue
                    counts = Counter("L" if j < i else "R"
                                     for j, (_, p) in enumerate(tree) if p == i)
                    d = "".join(side*counts[side] for side in order) + ("$" if h == -1 else "")
                    demands.setdefault(d, (unit["source"], unit["unit"], tree_id, i))
        maximal = [d for d in demands if not any(d != p and p.startswith(d) for p in demands)]
        if len(maximal) != 28:
            raise AssertionError("missing lower witness")
        print(order, "form", word, "has 28 incomparable demands (source, unit, tree, token)")
        for d in sorted(maximal):
            print(d, *demands[d])
        research = [p for p, u in zip(pages[:463], units[:463])
                    if u["group"] != "blog" or u["source"] in RESEARCH]
        # Restrict the whole-corpus LR assignment by monotonicity.
        r = v.forest(research, order)
        k = v.lower(r)["k"]
        if order == "LR":
            if k != 28:
                raise AssertionError("research subset LR width")
        else:
            checks(r, extra["researchRL"], 26)
        print("With only research updates among blog posts", len(r.words), order, k)


if __name__ == "__main__":
    run()
