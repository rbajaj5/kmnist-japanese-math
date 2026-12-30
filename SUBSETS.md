# Six Japanese cues suffice for 25/24

**れる, 話題, これ, 曲面, 対し, 全体** form the unique smallest subset of [draw `band-3880`](MATCHED.md#three-examples-from-the-draw-file) that preserves both minima. Of the 5,005 six-word subsets, only this one works. A subset succeeds **if and only if it contains all six**. Any combination of the remaining nine words can be added back.

[Audit instructions](GROK_SUBSETS.md) · [All 32,768 subsets](subsets.csv.gz) · [Counts and lower witnesses](subsets.json) · [Two upper certificates](subsets_proofs.json.gz) · [Verifier](subsets.py)

## What changes when nine words are removed?

| Cues | Cue occurrences | Positions tagged | Binary forms | Three-bit forms | LR | RL |
|---|---:|---:|---:|---:|---:|---:|
| None | 0 | 0 | 5,701 | 5,701 | 28 | 28 |
| Six required words | 1,091 | 12,553 | 7,231 | 7,918 | **25** | **24** |
| All 15 words | 1,273 | 14,094 | 7,301 | 8,178 | **25** | **24** |

The six words retain 85.7% of the cue occurrences and tag 89.1% of the positions marked by the full set. The nine optional forms are 本来, 示せ, 任意, ポイント, 平均値, 炙り出す, 顕著, 現れる and スタック. Token identity matters. For example, 現れる does not trigger れる.

We reused [Shinichi Mochizuki’s Japanese corpus](WIDER.md) through unit 463, with 133,706 retained tokens in 7,666 fixed trees across 71 sources. Removing a cue only changes which positions receive tags. Every word stays in the text. For each position we inspect up to eight retained tokens on either side within its tree, excluding the center. The binary tag records whether any cue appears. The three-bit tag records the union of the selected cues' [original slot labels](TRIAD.md#how-the-labels-were-assigned), preserving the family assignment from the random draw.

Under the [application-only grammar](KANAZAWA.md), $K$ minimizes the maximum number of categories assigned to any one output form while admitting every observed structure. LR consumes left dependents first. RL consumes right dependents first. The pair 25/24 is exact for both encodings on all **512** successful subsets. For each of the **32,256** misses we prove RL is at least 25. We did not try to optimize both scores for every miss.

## Why each word is necessary

Write one direction for each child in the order the head consumes its arguments. Append `$` at a root to require an atomic stop. The resulting string is a demand on the lexical category. Demands satisfied by the same category must all be prefixes of a common string. In particular, 24 pairwise prefix-incomparable demands for one output form force at least 24 categories.

Even with all 15 cues, unmarked し (ID 15), なる (47) and 対応 (249) each have 24 such RL demands. Their witness positions remain unmarked for **every** subset. For each indispensable cue the table identifies one more occurrence of one of these forms. Its only nearby cue from the 15 is the listed one. Its demand is incomparable with all 24 for that form.

| Required cue | ID | Count | Affected form | Position | Cue offset | Extra RL demand |
|---|---:|---:|---|---:|---:|---|
| れる | 208 | 326 | 対応 | 90386 | −3 | `RRRLLLLL$` |
| 話題 | 1366 | 21 | 対応 | 84343 | +2 | `RRRRRRRRRLL$` |
| これ | 172 | 248 | し | 12209 | −8 | `RLLLLLLLL$` |
| 曲面 | 1439 | 118 | なる | 30019 | −2 | `RRRLLLL$` |
| 対し | 20 | 284 | 対応 | 60242 | −7 | `RRRRRLLLL$` |
| 全体 | 449 | 94 | 対応 | 14168 | −5 | `RRLLLLLLL` |

Positions are global and zero-based. Offsets are measured from the affected token. The [witness file](subsets.json) gives source, unit, tree, local token and the full lists of incomparable paths with positions.

For example, at position 84343, 話題 two tokens later is the only cue. Dropping 話題 leaves this 対応 unmarked, adding a 25th incompatible demand to unmarked 対応. Removing more cues cannot mark that occurrence again. This argument covers every subset missing 話題, including those that also omit other required words.

**Eight is also the minimum symmetric radius for this pool.** At position 12209 the only cue is これ exactly eight positions to the left. At radius seven or smaller the additional し is unmarked even with every cue enabled. All 24 original unmarked witnesses remain unmarked, so RL is at least 25 at those radii. The six-word fit attains the target at eight.

## Why the six words suffice

We found one assignment of subtree result types per attachment order. Keep these assignments fixed across all subset choices. Each assignment determines the lexical category at every position from its own result and the ordered results of its children. The [checker](valency.py) verifies the applications, atomic roots and category counts. It checks the same assignment at both the six-word and 15-word endpoints.

For any intermediate subset containing all six and any input form, consider where its output categories can come from.

- Every unmarked occurrence is also unmarked with just the six required words. Its category belongs to the checked six-word unmarked inventory.
- Every marked occurrence is also marked with all 15 words. Its category belongs to the checked 15-word binary marked inventory. Each nonzero family mask uses a subset of this inventory.

Each inventory has at most 25 categories in LR and 24 in RL. These bounds apply to all intermediate subsets. In the opposite direction, the unmarked occurrences of し from the 15-word draw already force 25 in LR and 24 in RL. This proves equality throughout without assuming that adding cues always improves a fit.

## Counting the solutions

With the six fixed, each of the nine remaining cues is free. Exactly $\binom{9}{k-6}$ subsets of size $k$ succeed for $6\le k\le15$. Summing gives $2^9=512$. The independent [test](test_subsets.py) checks the RL widths for every mask directly from the tree data.

| Number of cues | 0–5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Successful subsets | 0 | 1 | 9 | 36 | 84 | 126 | 126 | 84 | 36 | 9 | 1 |

The minimum is specific to this 15-word pool, the fixed trees and the window rule. The parent was selected after examining the [frequency controls](MATCHED.md). The fraction 512/32,768 describes subsets of that selected parent. It does not estimate how often six fresh Japanese words would succeed.
