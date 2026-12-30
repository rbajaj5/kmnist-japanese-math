# How often do 15 frequency-matched Japanese words reach 25/26?

**43 of 10,000 sets (0.43%)** matched or improved on the [Sanskrit triad experiment](TRIAD.md) when each replacement was within 10% of its original frequency. **None of 10,000** did so under the closest possible frequency match. Both rules required exactly **1,273 cue occurrences** per draw. The stricter rule fixes four high-frequency words, so the two rates describe different populations.

[Audit instructions](GROK_MATCHED.md) · [Summary](matched.json) · [All draws](matched_draws.csv.gz) · [Exact fits](matched_fits.csv) · [Certificates](matched_proofs.json.gz)

## What counts as a match?

On the [71-source sample of Shinichi Mochizuki’s Japanese prose](WIDER.md), the minimum $K$ is the smallest possible maximum number of lexical categories assigned to any **one** output form. The grammar must admit the fixed application trees and may admit additional structures. LR consumes left dependents first and RL consumes right dependents first. The original endpoint was **28/28**. The 15 cues grouped under *lakṣaṇa*, *viprakarṣa* and *ānurūpya* gave **25/26**.

A draw succeeds if **the same 15 words** give $K_{\rm LR}\leq25$ and $K_{\rm RL}\leq26$. A tie is exactly 25/26. A better result improves at least one order while satisfying both limits. For example, 26/25 misses.

| Frequency rule | Draws | Exact ties | Better | Either | Misses |
|---|---:|---:|---:|---:|---:|
| Closest alternative | 10,000 | 0 | 0 | **0** | 10,000 |
| Within 10% per word | 10,000 | 25 | 18 | **43** | 9,957 |

The 18 improvements comprise **17 at 25/25** and **one at 25/24**. Every draw had the same classification with three family bits and with just one bit for any nearby cue. Among the 44 draws needing full fits, the two encodings gave identical minima in each order. The remaining draws have lower bounds sufficient to establish misses. Their exact minima could differ.

All 43 successful sets used larger alphabets than the original cues. The smallest successful alphabets had **7,858** forms with family bits and **7,040** with one bit, compared with **7,672** and **6,894** for the original cues. Lowering the maximum per form can cost more forms overall.

## What was randomized?

We kept units 1–463, all 133,706 retained tokens, 7,666 tree boundaries, parent links and the 5,701 input form IDs fixed. The [corpus inventory](corpus.json) documents the sources. “Word” means a retained Japanese surface token, including inflected fragments and function words. Sampling uses all eligible IDs without a part-of-speech filter.

Each original cue defines one slot. Exclude **all 15** original IDs from every pool. Sort eligible IDs numerically. Under the nearest rule, keep every ID minimizing the absolute difference from the slot count. Under the wider rule, keep all counts $c'$ with $10|c'-c|\le c$. For each candidate tuple draw independently and uniformly from each slot with Python `Random.choice`. Reject the whole tuple if an ID repeats or the counts fail to sum to 1,273. Repeat until each scheme has 10,000 accepted draws.

This gives uniform sampling over **admissible ordered assignments**. Slots may have overlapping pools in the wider scheme, so unordered sets with more admissible assignments can be more likely. Draws are with replacement across trials. All 10,000 unordered sets were distinct within each sample. The main seeds are 82594 and 92594, respectively (CPython 3.12). Two preliminary runs of 1,000 draws each with seeds 62594 and 72594 assessed the width filter only and are excluded.

- **Nearest.** Thirteen slots match exactly. 対応 (237) becomes 論 (239) and 同型 (270) becomes 年 (268). These differences cancel in the same family. Those two choices, 次 (357) for 定義 and かつ (92) for 写像 are forced. Together they account for 956 of 1,273 occurrences.
- **Within 10%.** Each slot has at least seven candidates before rejection. The overall count is fixed. Family totals can vary.

Keep the original family sizes of 4, 6 and 5. At every token inspect up to eight retained positions on either side **within its tree**, excluding the token itself. Combine the bits of all neighboring cues by OR. Store `8 * input_id + mask`, or replace every positive mask by 1 for the binary test. Overlapping windows arise from the actual text. In the [earlier shuffles](TRIAD.md#how-often-does-a-random-split-do-as-well) we reassigned existing masks instead.

### Three examples from the draw file

Counts are corpus occurrences. Rows follow the original slot order. Draw numbers are zero-based. The examples show the first nearest draw, the first wider tie, and the sole 25/24 draw.

| Family | Original cue | nearest-0 · miss | band-114 · 25/26 | band-3880 · 25/24 |
|---|---|---|---|---|
| L | 定義 (357) | 次 (357) | 次 (357) | れる (326) |
| L | 定める (22) | 乗除 (22) | 取り上げ (23) | 本来 (21) |
| L | 特徴 (9) | 主要 (9) | ごく (9) | 示せ (9) |
| L | 呼ぶ (63) | テーマ (63) | 一種 (66) | 任意 (65) |
| V | 距離 (28) | 付き (28) | 手法 (28) | ポイント (30) |
| V | 分離 (5) | 痛感 (5) | 負 (5) | 平均値 (5) |
| V | 隔たり (1) | 来たし (1) | 接点 (1) | 炙り出す (1) |
| V | 乖離 (4) | 始めよう (4) | 受け付け (4) | 顕著 (4) |
| V | 違い (19) | 大きく (19) | 含ま (18) | 現れる (18) |
| V | 区別 (23) | 体積 (23) | 相対的 (22) | 話題 (21) |
| A | 対応 (237) | 論 (239) | 私 (219) | これ (248) |
| A | 一致 (31) | はず (31) | 右辺 (29) | スタック (29) |
| A | 類似 (112) | 素 (112) | る (123) | 曲面 (118) |
| A | 同型 (270) | 年 (268) | 対し (284) | 対し (284) |
| A | 写像 (92) | かつ (92) | まず (85) | 全体 (94) |

## How we verified every classification

Use the [same grammar and category convention](KANAZAWA.md) as the earlier experiments. Each occurrence demands a string of child directions. Append `$` at a root to require an atomic stop. A category can satisfy only demands that are prefixes of its result spine. The number of distinct prefix-maximal demands for a form, its **width**, is therefore a lower bound on the number of categories it needs.

1. **19,956 immediate misses.** Look only at occurrences with mask zero. If their width for one form exceeds the limit in either order, both encodings fail. The draw file gives the first such order, input ID and width. The [tests](test_matched.py) recompute every rejection using sets of neighboring IDs independently of the [bitset implementation](matched.py).
2. **44 full evaluations.** For each surviving draw we checked assignments for both orders and both encodings. At each position reconstruct the lexical category from the results of the children and the position's own result. Roots must return the goal atom. One binary assignment works for the finer alphabet because a split can copy its parent form's categories. We recount categories under each encoding and prove a lower bound separately. Width alone meets the constructed upper bound in 174 of 176 fits.
3. **One exception in both encodings.** The LR lower bound for `band-8606` requires the argument below. Its 26/25 result explains why the width screen alone would have overcounted the successes by one. No timeouts or unsuccessful searches enter the miss count.

### Why band-8606 needs 26 on the left

Assume a budget of 25. At a form of width 25, each maximal demand must have exactly one category. Every shorter demand must use one of the categories whose maximal demand extends it. A child’s possible residual types are constrained by deleting its consumed directions from those maximal demands. All positions below are global and zero-based.

- Unmarked もの (output ID 1672) has width 24. Its three roots 4470, 28800 and 53344 have demand `LR$`. Their first children have forms of width 25. The possible suffixes are respectively {`$`, `RRRR`}, {`$`, `RR$`} and {`R$`, `RR$`, `RRR`}. A suffix without a stop permits further extension. The allowed residual lengths are consequently zero or at least four, zero or two, and at least one. No length belongs to all three.
- Thus `LR$` needs at least two categories. At budget 25 the other 23 maximal demands must each use exactly one. In particular roots 14171 and 22133 share the category for `LLR$`, including its first argument.
- The first child of 14171 can return only a type with spine `R$`. The first child of 22133 is itself unmarked もの with demand `LRR`. It must return that same type, forcing a full spine `LRRR$`. This spine is incomparable with all 24 maximal demands. The budget has no category left for it.

[`extra_lower`](matched.py) checks the positions, suffix lists and incomparability against each recoding. Both have a verified upper bound of 26.

## A bound for the entire nearest population

The nearest pools are disjoint, each pool has a constant frequency and every tuple meets the total. Multiplying the pool sizes gives **490,330,213,610,328,000** equally likely assignments. Exactly **4,370,252,743,620** survive the unmarked-width test. The true joint success rate is therefore **at most 0.000891288%** (about one in 112,197 or less). This counts a necessary condition only. It does not show whether any survivor actually succeeds.

[The counting code](nearest_bound.py) first marks positions covered by the four fixed words. Each remaining offending form is one unit over its limit. These are し, なる, 定義 and 対応 in LR, and 対応 in RL. For a maximal demand $p$, group together every position whose demand has $p$ as its **only** maximal extension. If each group still has an unmarked member, picking one per group gives pairwise incomparable demands. Conversely, if a whole group disappears, every remaining demand is a prefix of one of the other maximal demands. The width then falls by at least one.

Represent each possible cue by a bitset of positions it marks in groups that could disappear. Combine slots by bitwise union, counting multiplicities for choices with identical coverage. The resulting 238,560 distinct coverage states retain the full population weight. Keep states removing at least one group for each offending form. [The summary](matched.json) includes the counts after each constraint.

## Interpretation

The original cues are unusual under these frequency controls. The experiment also supplies Japanese alternatives that do as well or better, and the binary flag reproduces every observed joint outcome. We did not match topic, part of speech, source dispersion, number of covered windows or alphabet size. The cue list includes known high-width forms 定義 and 対応, and the window was explored on this corpus. Treat these frequencies as descriptive comparisons. They establish neither a causal advantage for Sanskrit meanings nor a held-out improvement or an asymptotic claim about $K(n)$.

Run `python3 -B check_matched.py --verify` offline from the repository root. See the [audit guide](GROK_MATCHED.md) for independent checks and file formats.
