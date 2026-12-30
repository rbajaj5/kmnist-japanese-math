# Audit request for the 15-word frequency controls

Please audit the [claim and proofs](MATCHED.md) on the immutable commit containing this file. Check whether 15 random Japanese cues matched to the [original 15](triad.py) meet **both** thresholds on the same draw. Report any discrepancy with a case ID, attachment order, output ID and the smallest reproducible counterexample you can find.

## Run offline

Clone the repository, record the commit and run from its root with CPython 3.12 and the standard library. The public numeric trees suffice. No OCR, language model, new parsing, source downloads or grammar search are needed.

~~~sh
git rev-parse HEAD
python3 -B check_matched.py --verify
python3 -B -m unittest discover -v
~~~

The verifier recomputes both 25/26 baselines from the existing certificates, regenerates the 20,000 draws, classifies them, checks all assignments and recounts the nearest population. It compares regenerated tables to the published files. `--quick` skips only the population count. To write the regenerated draw table to a new path use `python3 -B check_matched.py --verify --export ../control-draws.csv`.

| File | What to inspect |
|---|---|
| [matched.json](matched.json) | Reference cue IDs, counts and bits, pool sizes, seeds, outcomes and population counts |
| [matched_draws.csv.gz](matched_draws.csv.gz) | One row per accepted tuple. Each pair `id_for_X` and `count_for_X` replaces original ID X. A rejection gives an order, an unmarked **input** ID and a lower bound. Blank rejection fields require a full fit. |
| [matched_fits.csv](matched_fits.csv) | All 44 remaining cases. Counts of output forms, minima and pipe-separated **output** IDs witnessing the width. `nested` identifies the extra lower bound. |
| [matched_proofs.json.gz](matched_proofs.json.gz) | Per case and order, a list of zero-based positions with non-atomic subtree results. Omitted entries return the goal atom. Replay each certificate under both encodings. |
| [matched.py](matched.py), [check_matched.py](check_matched.py), [nearest_bound.py](nearest_bound.py) | Sampling, recoding, verification and exhaustive counting |
| [test_matched.py](test_matched.py) | Independent set-based check of every early rejection and regression cases |

## Independent checks

1. Derive slot pools from the first 463 units using [the corpus loader](growth.py). Confirm the original cues are ineligible, the 15 IDs are distinct, and the selected counts sum to 1,273. Account for the four fixed nearest slots and for ordered assignments in the wider pool.
2. Mark windows by walking outward from each cue occurrence, skipping its center and stopping at each tree boundary. Compare both the family mask and the any-cue flag to the verifier's position-based implementation. Confirm the lexical IDs still decode to the original tokens.
3. Check a rejection by collecting the direction paths of all unmarked occurrences with its input ID. Append the atomic stop at roots. Remove proper prefixes and duplicates. The resulting count must exceed the threshold for that order.
4. For each full fit, independently reconstruct all lexical categories from the sparse results and reduce the applications. Compare the maximum per output ID to the lower bound. Scrutinize `band-8606`, especially whether the two `LLR$` roots must share their first argument and whether the additional `LRRR$` path is incompatible with every maximal demand. A failed witness search alone cannot certify a miss.
5. Recount the nearest population. Check the equivalence between eliminating an exclusive demand class and reducing width by at least one, and preserve multiplicity when combining coverage states. Passing the filter is necessary. Its population fraction is an upper bound.
6. Tally ties and strict improvements separately. Discuss frequency matching, alphabet sizes, source composition and exploratory cue selection before making a linguistic interpretation.

## Recount the published outcomes without importing the experiment

~~~sh
python3 -B - <<'PY'
from collections import Counter
import csv, gzip

with gzip.open("matched_draws.csv.gz", "rt", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
with open("matched_fits.csv", encoding="utf-8") as f:
    fits = {r["case"]: r for r in csv.DictReader(f)}
assert len(rows) == len({r["case"] for r in rows}) == 20000
assert {r["case"] for r in rows if not r["lower"]} == set(fits)
for mode in ("triad", "binary"):
    totals = Counter()
    for r in rows:
        key = r["case"]
        result = "miss"
        if r["lower"]:
            assert int(r["lower"]) > {"LR": 25, "RL": 26}[r["reject_order"]]
        else:
            a, b = (int(fits[key][mode+"_"+side]) for side in ("LR", "RL"))
            if a <= 25 and b <= 26:
                result = "tie" if (a, b) == (25, 26) else "better"
        assert result == r[mode]
        totals[key.split("-")[0], result] += 1
    print(mode, totals)
PY
~~~

Expect 10,000 nearest misses. In the wider pool expect 9,957 misses, 25 ties and 18 improvements for each encoding. This last script checks the arithmetic only.
