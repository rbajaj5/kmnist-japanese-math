# Do three Sanskrit labels lower lexical valency?

**Renaming three Japanese words leaves the minimum at 28 in both orders.** Giving each word a context tag lowers the maximum to **25 left-first and 26 right-first**. One bit saying “any cue nearby” achieves the same result with **778 fewer forms**. The experiment finds an effect of splitting words by context, with no added reduction from keeping the three concepts distinct at this window size.

[Audit request](GROK_TRIAD.md) · [All 214 cases](triad.csv) · [Counts](triad.json) · [Rules](triad.py) · [Verifier](check_triad.py) · [Source inventory](corpus.json)

## What changed?

We reused the [71-source Japanese sample](WIDER.md) through unit 463. It contains 133,706 retained tokens in 7,666 trees from writings by 望月新一 (Shinichi Mochizuki). Each experiment preserves every token position, parent, tree boundary and word order. There is no new parse, translation of full passages or image recognition. We exclude the supplementary material beyond unit 463.

In the [original grammar](KANAZAWA.md), $K$ is the smallest achievable maximum number of categories attached to **one form** in an application-only lexicon that admits all the observed structures. A head consumes nearest dependents on one side and then the other. LR starts on the left, RL on the right. The goal is a single atom. We refit each alphabet and order independently. These are exact in-sample minima at the endpoint, with no penalty for extra parses.

| Recoding | Output forms | LR | RL |
|---|---:|---:|---:|
| Original surface forms | 5,701 | 28 | 28 |
| Rename three words one-to-one | 5,701 | 28 | 28 |
| Merge all 15 cues into their three families | 5,689 | 36 | 35 |
| Split only the three target words by nearby cues | 5,712 | 27 | 26 |
| Split those targets by a following verb form | 5,703 | 27 | 26 |
| Tag every position using only the three literal anchors, ±8 | 6,959 | 28 | 27 |
| Tag every position with the 15 cues, ±4 | 6,929 | 28 | 27 |
| **Tag every position with the 15 cues, ±8** | **7,672** | **25** | **26** |
| Tag every position with the 15 cues, ±16 | 8,399 | 25 | 26 |
| **One flag for any of the 15 cues, ±8** | **6,894** | **25** | **26** |

A rename preserves the equality pattern of all word occurrences. A merge can only raise the minimum or leave it unchanged, since any merged lexicon can be copied back to every input form. A split can only lower the minimum or leave it unchanged, since each new form can inherit the old inventory. Splitting shifts information into the alphabet. The three-bit version adds **1,971 forms**. Its particular LR certificate uses 18,865 distinct form–category pairs, up from 15,931. We did not minimize that total.

## How the labels were assigned

The Sanskrit names are mnemonics for three **proposed** families of Japanese cues. They express a hypothesis about useful context. No human supplied word-sense labels. For example, [Mochizuki uses 定義 and 対応 together](https://plaza.rakuten.co.jp/shinichi0329/diary/202001050000/). A correspondence can involve separated objects, but 対応 alone does not encode distance. It can also mean responding to a situation.

| Bit | Name and working gloss | Literal anchor (ID, count) | Other exact-token cues |
|---|---|---|---|
| 1 · L | *lakṣaṇa*, definition or identifying feature | 定義 (206, 357) | 定める, 特徴, 呼ぶ |
| 2 · V | *viprakarṣa*, distance or separation | 距離 (1404, 28) | 分離, 隔たり, 乖離, 違い, 区別 |
| 4 · A | *ānurūpya*, correspondence or conformity | 対応 (249, 237) | 一致, 類似, 同型, 写像 |

- **Rename** uses only the anchors. **Pool** replaces every cue word with its family name. The additional cues include loose associations.
- **Window** looks up to the chosen number of retained tokens in each direction within the same tree. Exclude the center. Bitwise OR all nearby family bits, so repeated cues count once and different families may co-occur. No parent indices, direction paths, category assignments, POS tags or fitted parameters choose the bits. A token that is itself a cue can receive a zero mask. No substring matching occurs, so 定義域 never triggers 定義.
- **Encoding** uses the pair (original form, mask), stored as `8 * form_id + mask`. Integer division by eight recovers the input ID. For example, a tree consisting of 定義, に, 対応 has masks 4, 5, 1. In the binary version replace every nonzero mask by 1. At ±8, 13,382 positions have a nonzero mask. Of these, 82 are anchors (45 定義, 4 距離, 33 対応).
- **Targets** keeps these masks only at anchor positions. **Followers** uses one flag only at anchors whose next retained token in the tree is さ, し, する, すれ, せ, でき, できる or しよう. This simple surface rule can separate many verbal uses from nominal uses. It is an imperfect proxy. The unaltered forms し (15) and なる (47) already force 27 LR and 26 RL, respectively. Both target-only strategies attain those floors.

## Does each cue family matter?

All subsets below use the same ±8 window. L, V and A here identify cue families. The letter L in LR instead indicates attachment order.

| Active families | LR | RL |
|---|---:|---:|
| None | 28 | 28 |
| L | 28 | 27 |
| V | 27 | 28 |
| A | 26 | 27 |
| L + V | 27 | 27 |
| L + A | 26 | 26 |
| V + A | 26 | 27 |
| L + V + A | 25 | 26 |

Removing the separation cues raises LR from 25 to 26 while RL stays at 26. Removing any of the three families raises at least one minimum. That finding concerns **which tokens trigger a flag**. Once all triggers are present, distinguishing the three families gives no advantage over detecting their union.

## How often does a random split do as well?

For each original form, shuffle the complete three-bit masks among its occurrences. The second version permits swaps only inside the same source ID as well. Both preserve the 7,672-symbol vocabulary, every output form's frequency, the joint distribution of bits within each original form and the input trees. The second also preserves these counts in each source. The two orders use the same draw.

| Shuffling scheme | LR ≤ 25 | RL ≤ 26 | Both on the same draw |
|---|---:|---:|---:|
| Within each form across sources | 2/99 | 53/99 | 1/99 |
| Within each form and source | 15/99 | 94/99 | 15/99 |

The left-first result is unusual under the broader shuffle. Much of that contrast weakens when source is held fixed. Right-first alone is easy to match. The restricted scheme leaves fewer positions free to move (77,427 versus 116,931 positions in blocks with more than one mask). Neither shuffle preserves the overlap of neighboring windows. The labels, cue lists and windows are exploratory, and the anchors include two known baseline bottlenecks. These are descriptive counts, with ties included. They do not establish a special role for Sanskrit, validate word senses, measure predictive performance, prove anything about a mathematical argument or determine the limit of $K(n)$.

## Why the minima are exact

Every certificate lists nondefault residual types at zero-based positions. Unlisted results are the goal atom. Reconstruct each lexical category by prepending the ordered argument directions and the assigned residuals of the children to the head's assigned result. The [checker](check_triad.py) validates the original forest, rejects assignments to roots, and reconstructs the distinct category sets. It caches the all-atomic case. A changed residual affects only that token and its direct parent.

For each occurrence, write L or R for each child consumed and append `$` at a root. A single lexical category can meet only demands that are prefixes of one common result spine, including its atomic stop. Thus prefix-incomparable demands force distinct categories. In **427 of 428 fits** this width at one or more forms matches the checked maximum. For the ±8 fit, unflagged し, なる, 対応 and 定義 each force 25 LR. Unflagged 対応 forces 26 RL.

### The extra lower bound

The V + A left-first case needs an additional lower-bound proof. The direct width is 25 and a certificate attains 26. To exclude 25, inspect the following **global, zero-based** positions.

1. Output forms 1040, 376 and 1992 each have 25 maximal demands. At budget 25, each maximal demand at a given form has its own unique type. Every other occurrence must use one of these types extending its demand.
2. Roots 103037 and 131614 have the same form 1040 and demand `LLLRR$`. They must therefore consume identical types in their second argument slot.
3. At the first root that child is 103018, form 376. Its demand `LLR` can extend only to `LLR$` or `LLRR$`. Its result after three applications is atomic or takes exactly one more argument.
4. At the other root the child is 131605, form 1992. Its demand `LRRRR` extends only to `LRRRRRRR`, leaving at least three arguments. These results cannot agree.

The function `slot_conflict` checks the widths, the shared parent type and the incompatible suffixes from the trees. This proves the lower bound independently of the search.

## Reproduce

Use Python 3.10+ with the standard library from this repository's root.

~~~sh
python3 -B check_triad.py --quick
python3 -B check_triad.py --verify
python3 -B -m unittest discover -v
~~~

The quick path verifies the 16 fixed cases in both orders. The full path adds 198 matched shuffles. [triad.csv](triad.csv) includes every draw, a SHA-256 of output symbols joined by single spaces in UTF-8, the two minima, all forms attaining the matching width (or `slot`), and the number of form–category pairs in the supplied witnesses. [triad.json](triad.json) records mask counts in numeric order 0–7, input counts and shuffle summaries. [triad_proofs.json.gz](triad_proofs.json.gz) is keyed by case and order. Replaying needs no downloads or prior fits.

For each shuffle, visit blocks in first-occurrence order, skipping blocks with constant masks. Use descending Fisher–Yates with Python `Random.random()` as in [triad.py](triad.py). For trial indices 0–98 the seeds start at 42594 across sources and 52594 within source. Use `python3 -B check_triad.py --search ../new-triad` to rediscover witnesses in a new directory. A different valid witness can change total entry counts. A failed search is inconclusive.

For an optional check of the Japanese labels, use the [source environment](WIDER.md#starting-from-the-sources) and run the following with the parser installed.

~~~sh
python3 -B triad_source.py ../jp-sources --fetch
~~~

This checks all 24 form IDs used by the cue lists, follower rule and なる control against 37 units from five source records (160, 164, 44, blog10, blog27). It verifies text fingerprints, reparses the Japanese and aligns the local IDs to the archived trees. Omit `--fetch` for existing files. The text itself is excluded. The original [coverage caveats](WIDER.md#coverage-and-uncertainty) still apply.

## Attribution

The Japanese sources and the application-grammar convention are credited in [SOURCES.md](SOURCES.md). Ravi Bajaj proposed the three Sanskrit concepts. The word lists, controls and analysis were developed for this project with OpenAI Codex. The labels are interpretive choices by the experimenters. For the lexical motivation see Nilanjan Das, [The Search for Definitions in Early Nyāya-Vaiśeṣika](https://www.dasnilanjan.com/uploads/5/7/6/4/57640813/the_search_for_definitions_in_early_nya%CC%84ya-vais%CC%81es%CC%A3ika_-_jip_submission.pdf#page=4), Apte's [viprakarṣa entry](https://www.wisdomlib.org/definition/viprakarsha) and Monier-Williams on [correspondence](https://kosha.sanskrit.today/word/en/correspondence).
