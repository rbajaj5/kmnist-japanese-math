"""Offline check of every corpus prefix, deletion, control and reported rigid cost."""
import argparse
from bisect import bisect_left
from collections import Counter
import csv
import gzip
import io
import json
from pathlib import Path

from count_rigid import CountedCompiler
from drop_widths import deletion_widths
from prefix_bounds import prefix_bounds
import valency as v

ROOT = Path(__file__).resolve().parent


def load(name):
    b = (ROOT / name).read_bytes()
    return json.loads(gzip.decompress(b) if name.endswith(".gz") else b)


def corpus():
    pages = load("trees.json") + load("corpus_trees.json.gz")
    docs = load("corpus.json")
    units, seen = [], set()
    for d in docs:
        if d["id"] in seen or d["start"] != len(units)+1 or d["units"] < 1:
            raise ValueError("bad source range")
        seen.add(d["id"])
        nums = d.get("pages", list(range(1, d["units"]+1)))
        if len(nums) != d["units"]:
            raise ValueError("bad page list")
        for j in nums:
            units.append(dict(source=d["id"], unit=j, group=d["group"]))
    if len(units) != len(pages):
        raise ValueError("source index length")
    return pages, units


def truncate(f, end):
    """Token indices agree on every prefix ending between complete trees."""
    occ = {w: ix[:bisect_left(ix, end)] for w, ix in f.occurrences.items() if ix[0] < end}
    return v.Forest(f.words[:end], f.parent[:end], f.children[:end], f.path[:end], occ)


def checks(f, cert, lower):
    lex, labels = v.check(f, cert)
    if lower != max(map(len, lex.values())):
        raise AssertionError("lower and upper differ")
    return lex, labels


def test_reductions(pages, units, order, obtain, k):
    ids = [u["source"] for u in units]
    masks = {}
    for name, groups in [
        ("no_family", ("baseline", "editions")),
        ("no_editions", ("editions",)),
        ("only_blog", ("baseline", "papers", "editions", "web")),
        ("only_papers", ("baseline", "editions", "web", "blog")),
    ]:
        masks[name] = {u["source"] for u in units if u["group"] in groups}
    masks["journals"] = set(ids) - {"160", "162", "163", "164"}
    independent = deletion_widths(pages, ids, order, masks)
    if independent["full"][0] != k:
        raise AssertionError("independent width differs")
    result = {}
    for group, entries in [("single", independent["by_document"]),
                           ("controls", independent["by_group"])]:
        values = {}
        for key, (width, winners) in entries.items():
            # If the width stays at k, restricting the full assignment attains it.
            drop = masks[key] if group == "controls" else {key}
            record = dict(k=width, forms=winners)
            if width != k or group == "controls":
                reduced = v.forest([p for p, d in zip(pages, ids) if d not in drop], order)
                checks(reduced, obtain(order+"_drop_"+key, reduced, width), width)
                record["tokens"] = len(reduced.words)
            values[key] = record
        result[group] = values
    result["histogram"] = dict(sorted(Counter(str(r["k"]) for r in result["single"].values()).items()))
    return result


def compute(obtain):
    pages, units = corpus()
    rows, sizes, summaries = [], [], {}
    counts, forms = Counter(), set()
    tokens = 0
    for n, (p, u) in enumerate(zip(pages, units), 1):
        sizes.append(sum(map(len, p["trees"])))
        tokens += sizes[-1]
        counts.update(p["counts"])
        forms.update(w for tree in p["trees"] for w, _ in tree)
        rows.append(dict(n=n, **u, trees=counts["keep"], tokens=tokens, forms=len(forms)))
        if n == len(units) or u["group"] != units[n]["group"]:
            summaries[n] = dict(**rows[-1], counts=dict(counts))
    main = next(n for n, s in summaries.items() if s["group"] == "blog")
    report = dict(endpoints=list(summaries.values()), witnesses={}, deletions={})
    original = load("types.json")
    for order in ("LR", "RL"):
        f = v.forest(pages, order)
        bounds = list(prefix_bounds(f, sizes))
        proofs = []
        for n, (lo, fixed) in enumerate(bounds, 1):
            row = rows[n-1]
            row[order] = lo["k"]
            if order == "RL" and fixed != row["all_S"]:
                raise AssertionError("unexpected all-S difference")
            row["all_S"] = fixed
            if n > 1 and lo["k"] < bounds[n-2][0]["k"]:
                raise AssertionError("a positive structural minimum cannot fall")
            # The upper certificate at a run's right end also works on
            # every earlier prefix in that run by deleting complete trees.
            if n not in summaries and bounds[n][0]["k"] == lo["k"]:
                continue
            part = truncate(f, row["tokens"])
            if v.lower(part) != lo:
                raise AssertionError("incremental witness differs from direct calculation")
            cert = original[n-1][order] if n <= len(original) else obtain(order+str(n), part, lo["k"])
            lex, labels = checks(part, cert, lo["k"])
            proofs.append(dict(through=n, residuals=len(cert), **lo))
            if n in summaries:
                summaries[n][order] = lo["k"]
                summaries[n]["all_S"] = fixed
                if order == "LR" and n in (18, 341, 409, main, 783, len(pages)):
                    summaries[n]["rigid_LR"] = CountedCompiler(lex).report(part, labels)
        report["witnesses"][order] = proofs
        report["deletions"][order] = test_reductions(
            pages[:main], units[:main], order, obtain, rows[main-1][order])
    buf = io.StringIO()
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return report, buf.getvalue()


def replay():
    proofs = load("corpus_proofs.json.gz")
    def get(key, f, k):
        return proofs.pop(key)
    report, table = compute(get)
    if proofs:
        raise ValueError(f"unused certificates {sorted(proofs)}")
    return report, table


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    op = cli.add_mutually_exclusive_group()
    op.add_argument("--verify", action="store_true")
    op.add_argument("--search", type=Path, help="discover new witnesses in a fresh directory")
    opts = cli.parse_args()
    if opts.search:
        from search_types import search
        opts.search.mkdir()
        found = {}
        def discover(key, f, k):
            proof = search(f, k, attempts=90, steps=850)
            if proof is None:
                raise RuntimeError(f"inconclusive search for {key}")
            found[key] = proof
            return proof
        result, table = compute(discover)
        (opts.search / "corpus_proofs.json.gz").write_bytes(
            gzip.compress(json.dumps(found, separators=(",", ":")).encode(), mtime=0))
        (opts.search / "growth.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        (opts.search / "growth.csv").write_text(table, encoding="utf-8")
    else:
        result, table = replay()
        if opts.verify:
            if result != load("growth.json") or table != (ROOT / "growth.csv").read_text():
                raise SystemExit("results changed")
            print("Verified all 865 prefixes in both orders, 142 deletions, 10 controls and 6 LR costs.")
        else:
            print(json.dumps(result, indent=2))
