# Audit request for the six-word minimum

Please independently check the [subset result](SUBSETS.md) at this commit. The claim concerns all subsets of `band-3880` from the [parent experiment](https://github.com/rbajaj5/kmnist-japanese-math/commit/7b6931d7927ee7c3f4b1f4b4f3bb5c58f87fedbb). For both tag encodings, the pair 25/24 occurs exactly when the subset includes IDs 208, 1366, 172, 1439, 20 and 449. If a claim fails, give the mask, attachment order, position and conflicting paths or categories.

## Replay from the repository root

Use Python 3.10+ and the standard library. The numeric trees and certificates suffice offline.

~~~sh
git rev-parse HEAD
python3 -B subsets.py --verify
python3 -B -m unittest test_subsets -v
~~~

The full project suite is `python3 -B -m unittest discover -v`. To save a new uncompressed table, run `python3 -B subsets.py --verify --export ../verified-subsets.csv` with a fresh output path.

## Files and conventions

- [slots and witnesses](subsets.json) lists the 15 input IDs in the order of [the recorded draw](matched_draws.csv.gz). Bit 0 is れる and bit 14 is 全体. These 15 selection bits are separate from the original family bits 1, 2 and 4. The six-word mask is 30209, the full mask is 32767 and the empty mask is 0.
- [subset table](subsets.csv.gz) has one row per integer mask. `cue_occurrences` counts cue tokens, while `tagged_positions` counts tokens receiving a nonzero tag. `exact` reports both optima. A `miss` gives one missing required ID and a sufficient RL lower bound. Its exact-score fields are intentionally blank.
- [proofs](subsets_proofs.json.gz) contains two lists of position and residual-type pairs, keyed by LR and RL. Positions are zero-based and unlisted results are atomic. The same pair of certificates covers all 512 winners.
- [subsets.py](subsets.py) discovers necessary words from isolated occurrences, checks both endpoints and regenerates every row. [test_subsets.py](test_subsets.py) independently constructs the tree directions and neighborhood sets to test every mask and the shared category bounds.

## What to challenge

1. Check the input against [matched_fits.csv](matched_fits.csv). Use the first 463 units in [corpus order](corpus.json). Recompute the ±8 windows with the center excluded. No window may cross a tree boundary. The three-bit version retains each selected cue's original family assignment.
2. For each of the six positions, verify the listed cue is the sole trigger from the full pool. Check its RL demand against each of the 24 unmarked paths recorded under `unmarked_RL` for that form. Compare prefixes in **both** directions. Root stops count. Confirm that at 12209 the sole trigger has offset −8.
3. Independently reconstruct the category at each position from its ordered child results and its own result. Require an atomic root. For every input ID count distinct categories separately on positions unmarked by the six and positions marked by the 15. These two sets of positions may overlap. Each count must respect the appropriate budget. Verify that every intermediate output class is contained in one of these two inventories.
4. Check `unmarked_15` for the lower bound on each winner. Here 15 is the input ID for し. Its always-unmarked occurrences force 25 LR and 24 RL. Finally, check that 512 subsets succeed, only one at size six, and all other subsets fail RL.
5. State the scope of the result. This is a finite, post-selection minimum within one draw. A search over all 5,701 input forms would be a different experiment.

## Recount the result file

This short check tests the file arithmetic only. The grammar checks above are essential.

~~~sh
python3 -B - <<'PY'
from collections import Counter
import csv, gzip
from math import comb
with gzip.open("subsets.csv.gz", "rt", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 32768 and {int(r["mask"]) for r in rows} == set(range(32768))
wins = {int(r["mask"]) for r in rows if (r["LR"], r["RL"]) == ("25", "24")}
assert wins == {m for m in range(32768) if m & 30209 == 30209}
counts = Counter(m.bit_count() for m in wins)
assert counts == {k: comb(9, k-6) for k in range(6, 16)}
print(len(wins), sorted(counts.items()))
PY
~~~

## Optional witness rediscovery

The two assignments were found with [lexical unification](search_types.py) on the binary six-word input. The check does not rely on a search being successful. To try the original settings, run this in the same Python environment (CPython 3.12 for the recorded run).

~~~python
import search_types
import subsets as s

x = s.triad.Inputs()
hits = list(s.contexts(x.trees))
words = x.split([int(bool(h & 30209)) for h in hits])
found = {}
for side, k, seed, attempts, steps in [("LR", 25, 42594, 200, 1000), ("RL", 24, 338, 150, 500)]:
    f = s.triad.relabel(s.v.forest(x.pages, side), words)
    found[side] = search_types.search(f, k, seed=seed, attempts=attempts, steps=steps)
    if found[side] is None:
        raise RuntimeError("inconclusive search")
summary, _ = s.run(found)
print(summary["endpoints"])
~~~

A new fit for just six words need not also cover the supersets. The last step checks both endpoints.
