"""Verify the frequency-matched Japanese controls, without a parser or network."""
import argparse
from collections import Counter
import csv
import gzip
import io
import json
from pathlib import Path

from check_triad import Checker
from growth import load
import matched as m
import nearest_bound
import triad

ROOT = Path(__file__).resolve().parent


def table(rows):
    buf = io.StringIO()
    out = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return buf.getvalue().encode("utf-8")


def fit(x, ids, checks, proofs, nested=False):
    """One binary upper assignment also works for every refinement of the flag."""
    detailed = m.encode(x, ids)
    binary = x.split([int(w % 8 != 0) for w in detailed])
    result = {}
    if set(proofs) != set(m.LIMITS):
        raise ValueError("incomplete witness")
    for mode, words in (("triad", detailed), ("binary", binary)):
        result[mode+"_forms"] = len(set(words))
        for side, c in checks.items():
            if side == "LR" and nested:
                k = m.extra_lower(triad.relabel(c.f, words))
                if k != max(map(len, c.upper(words, proofs[side]).values())):
                    raise ValueError("unmatched special lower bound")
                witness = "nested"
            else:
                k, witness, _ = c.verify(words, proofs[side])
            result[mode+"_"+side] = k
            result[mode+"_"+side+"_width_ids"] = witness
    return result


def benchmark(x, checks):
    """Rederive both reference thresholds using the earlier public certificates."""
    old = load("triad_proofs.json.gz")
    for name, binary in (("window8", False), ("any8", True)):
        words = m.encode(x, m.SLOTS, binary)
        scores = {side: c.verify(words, old[name+"_"+side])[0] for side, c in checks.items()}
        if scores != m.LIMITS:
            raise ValueError("benchmark changed")


def run(proofs, quick=False):
    x = triad.Inputs()
    checks = {side: Checker(x.pages, side) for side in m.LIMITS}
    benchmark(x, checks)
    screen = m.Screen(x, {side: c.f for side, c in checks.items()})
    if m.pools(x.counts, "nearest") != nearest_bound.nearest_pools(x.counts):
        raise ValueError("nearest pools disagree")
    summary = dict(tokens=len(x.words), sources=len(set(x.sources)), radius=8,
                   thresholds=m.LIMITS, cue_occurrences=sum(x.counts[w] for w in m.SLOTS),
                   slots=[dict(id=w, word=triad.FORMS[w], count=x.counts[w],
                               bit=triad.CUES[w]) for w in m.SLOTS])
    if not quick:
        summary["nearest_population"] = nearest_bound.count(x)
    rows, fitted, used = [], [], set()
    for scheme, seed in m.SEEDS.items():
        sets, totals = set(), Counter()
        pools = m.pools(x.counts, scheme)
        stats = dict(seed=seed, trials=m.N, pool_sizes=list(map(len, pools)))
        for i, ids in enumerate(m.draws(x.counts, scheme)):
            if (len(set(ids)) != len(m.SLOTS) or set(ids).intersection(m.SLOTS)
                    or any(w not in p for w, p in zip(ids, pools))):
                raise ValueError("invalid control set")
            total = sum(x.counts[w] for w in ids)
            if total != summary["cue_occurrences"]:
                raise ValueError("frequency mismatch")
            sets.add(tuple(sorted(ids)))
            key = f"{scheme}-{i}"
            row = dict(case=key)
            for cue, w in zip(m.SLOTS, ids):
                row[f"id_for_{cue}"] = w
                row[f"count_for_{cue}"] = x.counts[w]
            block = screen.reject(ids)
            if block:
                side, w, lower = block
                if lower <= m.LIMITS[side]:
                    raise ValueError("insufficient rejection")
                row.update(reject_order=side, unmarked_input_id=w, lower=lower,
                           triad="miss", binary="miss")
            else:
                values = fit(x, ids, checks, proofs[key], nested=(key == "band-8606"))
                used.add(key)
                fitted.append(dict(case=key, **values))
                row.update(reject_order="", unmarked_input_id="", lower="")
                for mode in ("triad", "binary"):
                    a, b = (values[mode+"_"+side] for side in ("LR", "RL"))
                    if a > m.LIMITS["LR"] or b > m.LIMITS["RL"]:
                        row[mode] = "miss"
                    elif (a, b) == (m.LIMITS["LR"], m.LIMITS["RL"]):
                        row[mode] = "tie"
                    else:
                        row[mode] = "better"
            rows.append(row)
            for mode in ("triad", "binary"):
                totals[mode, row[mode]] += 1
            totals["screen"] += int(bool(block))
        stats.update(distinct_unordered_sets=len(sets), screened_out=totals["screen"])
        for mode in ("triad", "binary"):
            stats[mode] = {k: totals[mode, k] for k in ("tie", "better", "miss")}
            if sum(stats[mode].values()) != m.N:
                raise ValueError("trials do not sum")
        summary[scheme] = stats
    if used != set(proofs):
        raise ValueError("unused certificate")
    return summary, table(rows), table(fitted)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--verify", action="store_true", help="verify all results (default)")
    cli.add_argument("--quick", action="store_true", help="skip exhaustive nearest-space count")
    cli.add_argument("--export", type=Path, help="save regenerated draw CSV to a new path")
    args = cli.parse_args()
    summary, draws, fits = run(load("matched_proofs.json.gz"), quick=args.quick)
    expected = load("matched.json")
    if args.quick:
        expected.pop("nearest_population")
    if (summary != expected or draws != gzip.decompress((ROOT/"matched_draws.csv.gz").read_bytes())
            or fits.decode() != (ROOT/"matched_fits.csv").read_text(encoding="utf-8")):
        raise SystemExit("matched results differ")
    if args.export:
        with args.export.open("xb") as handle:
            handle.write(draws)
    print("Verified both benchmarks and all frequency-matched draws.")
    for scheme in m.SEEDS:
        print(scheme, summary[scheme])
    if not args.quick:
        print("Nearest-frequency population bound", summary["nearest_population"])


if __name__ == "__main__":
    main()
