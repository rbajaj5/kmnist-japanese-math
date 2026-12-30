"""Classify every sublist of band-3880 by lower witnesses and two shared fits."""
import argparse
from collections import Counter
import csv
import gzip
import io
from pathlib import Path

from growth import corpus, load
import triad
import valency as v

ROOT = Path(__file__).resolve().parent
PARENT = "band-3880"
CUES = {
    208: "れる", 2332: "本来", 1460: "示せ", 877: "任意", 363: "ポイント",
    3099: "平均値", 5665: "炙り出す", 1638: "顕著", 221: "現れる", 1366: "話題",
    172: "これ", 216: "スタック", 1439: "曲面", 20: "対し", 449: "全体",
}
BITS = {w: 1 << j for j, w in enumerate(CUES)}
ALL = (1 << len(CUES)) - 1
TARGET = {"LR": 25, "RL": 24}


def parent(counts):
    """Check the source draw, including slot order, frequencies and both scores."""
    with gzip.open(ROOT/"matched_draws.csv.gz", "rt", encoding="utf-8") as f:
        row, = (r for r in csv.DictReader(f) if r["case"] == PARENT)
    with (ROOT/"matched_fits.csv").open(encoding="utf-8") as f:
        fit, = (r for r in csv.DictReader(f) if r["case"] == PARENT)
    if tuple(int(row[f"id_for_{slot}"]) for slot in triad.CUES) != tuple(CUES):
        raise ValueError("wrong parent or cue order")
    if any(int(row[f"count_for_{s}"]) != counts[w] for s, w in zip(triad.CUES, CUES)):
        raise ValueError("cue count changed")
    for mode in ("binary", "triad"):
        if {s: int(fit[mode+"_"+s]) for s in TARGET} != TARGET:
            raise ValueError("parent scores changed")


def contexts(trees, radius=8):
    """Scatter individual cue bits to neighbors. Never tag the center itself."""
    if radius < 0:
        raise ValueError("negative radius")
    for tree in trees:
        seen = [0] * len(tree)
        for j, w in enumerate(tree):
            if w in BITS:
                for i in range(max(0, j-radius), min(len(tree), j+radius+1)):
                    if i != j:
                        seen[i] |= BITS[w]
        yield from seen


def leaves(f, hits, w):
    """One occurrence per maximal demand at an always-unmarked input form."""
    positions = {}
    for i in f.occurrences[w]:
        if hits[i] == 0:
            positions.setdefault(v.demand(f, i), i)
    return {p: positions[p] for p in v.maxima(set(positions))}


def requirements(f, hits, limit):
    """Discover mandatory cues from single positions, without a preset subset."""
    forced, bases = {}, {}
    for w, indices in f.occurrences.items():
        if len(indices) < limit:
            continue
        paths = leaves(f, hits, w)
        if len(paths) != limit:
            continue
        for i in indices:
            bit = hits[i]
            if bit.bit_count() != 1 or bit in forced:
                continue
            d = v.demand(f, i)
            if all(not (d.startswith(p) or p.startswith(d)) for p in paths):
                forced[bit] = (w, i, d)
                bases[w] = paths
    return forced, bases


def coordinates(pages, units, indices):
    """Locate a global position and all nearby cues in the numeric trees."""
    pos, locations = 0, {}
    for page, unit in zip(pages, units):
        for t, tree in enumerate(page["trees"]):
            for j in range(len(tree)):
                if pos in indices:
                    offsets = [i-j for i, (w, _) in enumerate(tree)
                               if w in CUES and 0 < abs(i-j) <= 8]
                    locations[pos] = dict(source=unit["source"], unit=unit["unit"],
                                          tree=t, token=j, cue_offsets=offsets)
                pos += 1
    return locations


def certify(x, f, hits, core, cert, target):
    """Use the same position-wise assignment at both ends of the interval.

    Any intermediate zero class is contained in the core's zero class.
    Any nonzero class, including a family mask, lies in the full binary
    positive class for that input form. This does not require monotonic K.
    """
    forms = {}
    for name, mask in (("minimum", core), ("full", ALL)):
        words = x.split([int(bool(h & mask)) for h in hits])
        lex, _ = v.check(triad.relabel(f, words), cert)
        if max(map(len, lex.values())) != target:
            raise ValueError("endpoint assignment exceeds or misses target")
        forms[name] = dict(binary=len(lex))
        # Replay the finer encoding as a separate cross-check.
        cues = {w: b for w, b in zip(CUES, triad.CUES.values()) if BITS[w] & mask}
        tags = [tag for t in x.trees for tag in triad.flags(t, 8, cues)]
        if [bool(tag) for tag in tags] != [bool(h & mask) for h in hits]:
            raise ValueError("tagging rules disagree")
        lex, _ = v.check(triad.relabel(f, x.split(tags)), cert)
        if max(map(len, lex.values())) != target:
            raise ValueError("family assignment differs")
        forms[name]["triad"] = len(lex)
    return forms


def covered(hits):
    """Count positions hit by each mask via subset sums on the complement."""
    sums = [0] * (ALL+1)
    for h, count in Counter(hits).items():
        sums[h] = count
    for bit in BITS.values():
        for mask in range(ALL+1):
            if mask & bit:
                sums[mask] += sums[mask ^ bit]
    return [len(hits) - sums[ALL ^ mask] for mask in range(ALL+1)]


def enumerate_masks(counts, hits, core):
    """Apply the proved alternatives to every subset, including the empty one."""
    totals, wins = Counter(), Counter()
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["mask", "size", "cue_occurrences", "tagged_positions",
                     "outcome", "missing_required_id", "RL_lower", "LR", "RL"])
    coverage = covered(hits)
    for mask, tagged in enumerate(coverage):
        n = mask.bit_count()
        totals[n] += 1
        freq = sum(counts[w] for w, bit in BITS.items() if mask & bit)
        missing = next((w for w, b in BITS.items() if core & b and not mask & b), None)
        if missing is None:
            wins[n] += 1
            result = ("exact", "", TARGET["RL"], TARGET["LR"], TARGET["RL"])
        else:
            result = ("miss", missing, TARGET["RL"]+1, "", "")
        writer.writerow([mask, n, freq, tagged, *result])
    by_size = [dict(size=n, tested=totals[n], exact=wins[n]) for n in sorted(totals)]
    return by_size, output.getvalue().encode("utf-8")


def run(proofs):
    x = triad.Inputs()
    parent(x.counts)
    hits = list(contexts(x.trees))
    fs = {s: v.forest(x.pages, s) for s in TARGET}
    if any(f.words != x.words for f in fs.values()) or len(hits) != len(x.words):
        raise ValueError("misaligned input")
    if set(proofs) != set(TARGET):
        raise ValueError("need one assignment per order")

    forced, bases = requirements(fs["RL"], hits, TARGET["RL"])
    core = sum(forced)
    loc = coordinates(x.pages, corpus()[1], {i for w, i, d in forced.values()})
    witnesses = []
    for w, bit in BITS.items():
        if bit in forced:
            form, pos, demand = forced[bit]
            witnesses.append(dict(cue=w, form=form, position=pos, demand=demand, **loc[pos]))
    # One extra path remains exposed even with all 15 words at radius seven.
    short = list(contexts(x.trees, 7))
    boundary = [a["position"] for a in witnesses if not short[a["position"]]]
    if not boundary:
        raise ValueError("no radius-seven obstruction")

    floors, endpoints = {}, {}
    for side, f in fs.items():
        # The full draw's unmarked し stays unmarked for every subset.
        floors[side] = leaves(f, hits, 15)
        if len(floors[side]) != TARGET[side]:
            raise ValueError("missing universal lower bound")
        checked = certify(x, f, hits, core, proofs[side], TARGET[side])
        if endpoints and endpoints != checked:
            raise ValueError("endpoint alphabets disagree")
        endpoints = checked
    by_size, table = enumerate_masks(x.counts, hits, core)
    for name, mask in (("minimum", core), ("full", ALL)):
        endpoints[name].update(mask=mask, ids=[w for w in CUES if mask & BITS[w]],
                               occurrences=sum(x.counts[w] for w in CUES if mask & BITS[w]),
                               tagged_positions=sum(bool(h & mask) for h in hits))
    summary = dict(parent=PARENT, radius=8, tokens=len(x.words), target=TARGET,
                   slots=[dict(id=w, word=CUES[w], bit=BITS[w], family=b, count=x.counts[w])
                          for w, b in zip(CUES, triad.CUES.values())],
                   endpoints=endpoints, tested=ALL+1, exact=sum(r["exact"] for r in by_size),
                   by_size=by_size, necessary=witnesses, radius_seven_obstructions=boundary,
                   unmarked_RL={str(w): paths for w, paths in bases.items()},
                   unmarked_15=floors)
    return summary, table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="verify all results (default)")
    parser.add_argument("--export", type=Path, help="save a new uncompressed CSV")
    args = parser.parse_args()
    summary, table = run(load("subsets_proofs.json.gz"))
    if (summary != load("subsets.json")
            or table != gzip.decompress((ROOT/"subsets.csv.gz").read_bytes())):
        raise SystemExit("subset results differ")
    if args.export:
        with args.export.open("xb") as out:
            out.write(table)
    chosen = summary["endpoints"]["minimum"]["ids"]
    print("Unique minimum:", len(chosen), ", ".join(CUES[w] for w in chosen))
    print(f'{summary["exact"]}/{summary["tested"]} subsets achieve 25/24 in both encodings.')


if __name__ == "__main__":
    main()
