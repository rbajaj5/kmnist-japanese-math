# How many categories does a word need?

On 18 pages of [Shinichi Mochizuki’s Japanese lecture notes](SOURCES.md), the smallest possible maximum number of lexical categories per surface form reached **8**. This holds for two ways of turning the same automatic parses into application trees. One reached 8 after eight pages, the other after fifteen. **The sample does not settle whether the minimum is unbounded.**

[Numeric results](k_results.json) · [Verifier](measure_k.py) · [Audit instructions](GROK_K.md) · [Sources](SOURCES.md)

![Left-first reaches eight at n=8, right-first at n=15, rigid recoding stays at one on a new alphabet.](k.svg)

## What was minimized

Use Kanazawa’s sense of a $k$-valued categorial grammar. For each prefix of $n$ pages, let $D_n$ be its supplied binary functor–argument structures, with a word form at each leaf, an application direction at each internal node and a common atomic goal $S$. Define

$$K(n)=\min_{G\,:\,D_n\subseteq\mathrm{FA}(G)}\ \max_{w} |\mathrm{Lex}_G(w)|.$$

Here $\mathrm{FA}(G)$ denotes the set of directed structures licensed by $G$. Each form has a single shared inventory of finite categories. The only rules are right application $(A/B)\ B\Rightarrow A$ and left application $B\ (B\backslash A)\Rightarrow A$. Additional primitive atoms are allowed. Other parses and strings may also be accepted. There is no penalty for overgeneration. The measurements are in-sample constraints on a lexicon, with no predictive accuracy claim.

A form can need several categories because of the way the parser attaches modifiers. The measurement cannot count word senses, assess the author's reasoning or recover an inherent constant of Japanese. The separate [masked retrieval experiment](README.md) uses KMNIST labels. This experiment uses the Japanese page strings directly.

## Results in printed order

$n=1$ means printed page 2. **LR** consumes left dependents before right ones, **RL** the reverse. **All S** gives the LR upper bound obtained by forcing every completed dependency subtree to have type $S$. **Pairs** uses a separate two-symbol grammar below. **Rigid** counts categories per output letter after compiling the LR witness. Each prefix uses its own grammar and code. Encoded lengths can fall as witnesses change.

| Pages $n$ | Through p. | Tokens | LR | RL | All S | Pairs | Rigid | Encoded LR positions |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 237 | 3 | 2 | 4 | 1 | 1 | 2,721,135 |
| 2 | 3 | 472 | 4 | 3 | 5 | 2 | 1 | 9,692,970 |
| 3 | 4 | 694 | 4 | 3 | 5 | 2 | 1 | 20,236,958 |
| 4 | 5 | 981 | 5 | 4 | 6 | 2 | 1 | 24,844,373 |
| 5 | 6 | 1,281 | 5 | 4 | 6 | 3 | 1 | 44,273,165 |
| 6 | 7 | 1,447 | 5 | 5 | 6 | 3 | 1 | 82,835,701 |
| 7 | 8 | 1,602 | 5 | 5 | 7 | 3 | 1 | 167,028,436 |
| 8 | 9 | 1,728 | 8 | 7 | 9 | 3 | 1 | 84,607,292 |
| 9 | 10 | 1,890 | 8 | 7 | 9 | 3 | 1 | 93,402,492 |
| 10 | 11 | 2,117 | 8 | 7 | 10 | 3 | 1 | 165,920,015 |
| 11 | 12 | 2,251 | 8 | 7 | 10 | 3 | 1 | 177,224,393 |
| 12 | 13 | 2,447 | 8 | 7 | 10 | 3 | 1 | 196,127,385 |
| 13 | 14 | 2,585 | 8 | 7 | 10 | 3 | 1 | 208,218,723 |
| 14 | 15 | 2,669 | 8 | 7 | 10 | 3 | 1 | 215,467,355 |
| 15 | 16 | 2,904 | 8 | 8 | 12 | 3 | 1 | 234,501,806 |
| 16 | 17 | 3,114 | 8 | 8 | 12 | 3 | 1 | 265,275,182 |
| 17 | 18 | 3,311 | 8 | 8 | 12 | 3 | 1 | 327,887,735 |
| 18 | 19 | 3,506 | 8 | 8 | 13 | 3 | 1 | 424,608,476 |

## From text to application trees

[parse_prose.py](parse_prose.py) starts with the [same extraction](METHOD.md) of printed pages 2–19. It cleans markup, applies NFC, replaces delimited display and inline formulas with a spaced fullwidth Ｘ, splits at blank lines, strips bold markers and normalizes whitespace. Each block with at least one hiragana character is sent separately to [GiNZA](SOURCES.md). Page boundaries are kept. Some headings, incomplete sentences and formula residue can survive.

Within each predicted sentence, keep tokens containing a character in `[一-鿿ぁ-ゖァ-ヺー]`, excluding punctuation, space and symbol POS tags. Reattach through deleted ancestors to the nearest retained ancestor. Require a single root and contiguous subtrees. The run excluded 9 empty units, 11 multi-root units with 123 tokens and zero further units for nonprojectivity. It retained **239 trees, 3,506 tokens and 600 distinct surface forms**. No lemmatization or hand correction was applied. These are automatic analyses, including fragments.

[trees.json](trees.json) stores each retained tree as a list of `[form_id, parent_index]` in surface order. IDs start at zero in order of first appearance. Parent indices are local to a tree, with −1 at the root. We treat each head as functor and each dependent as an argument, including modifiers. On each side attach nearest first. [valency.py](valency.py) checks adjacency at every application. An alternative parse, tokenization, treatment of modifiers or goal convention could change the answers.

## Why the minima are exact

**Lower bound.** Follow a lexical type through its successive results, recording L or R for the next argument. Each token forces a prefix of this sequence. Append a stop marker `$` at a root, because its final result must be atomic. A nonroot can still return a functor. One type cannot meet two prefix-incomparable demands. For each form count its distinct prefix-maximal demands. The largest such count is a lower bound.

In the full LR sample form 267 (論, 25 occurrences) alone forces eight. These demands can be checked on just three printed pages.

| Printed page | Demands used in the witness |
|---|---|
| 5 | `LLLLLL` |
| 8 | `RRR`, `LLRRR$`, `LLLRRRR` |
| 9 | `LLRRRR`, `LRRR`, `LLL$`, `LL$` |

**A finite-type obstruction.** At equality with the prefix bound for a form, every maximal demand gets exactly one type. Any occurrence with a unique maximal extension must use that extension's type. Suppose a parent and child of the same form are thereby forced to share a type $T$. Let the child consume $r$ arguments and appear as the parent's argument at zero-based index $j$. If $r\le j$, the child's result (the suffix of $T$ after $r$ applications) contains the required argument at $j$ as a proper subterm. That argument would equal the suffix itself, impossible for a finite term. Increase this form's lower bound by one.

For full RL, form 267 has seven maximal demands. Token 1636 has `RRRLL$` and its fifth argument, token 1631, has `RRRL`. The latter extends uniquely to the former and $r=j=4$. This forces eight. Token indices are zero-based across retained trees.

**Upper bound.** [types.json](types.json) gives a sparse list of `[token_index, result_type]` per prefix and direction. Unlisted subtree results are $S$ (the empty list). A list of direction and argument-type pairs gives a result spine ending in $S$, outermost first. Prepend each token's ordered child directions and child results to its own result to reconstruct its lexical category. The checker reduces every tree, verifies the atomic root and counts distinct categories per form. All 36 upper bounds meet their corresponding lower bounds. The final LR witness uses 1,088 form–category assignments with just 17 nondefault subtree results.

The certificate search is heuristic. It merges compatible lexical types by changing subtree results and includes a hand-chosen `RLLL` result for certain RL conflicts. Failure of this search would be inconclusive. Verification needs neither the search nor its choices.

## Is the apparent plateau an artifact of page order?

For **any subset** of these 18 pages, the LR minimum equals 8 **if and only if** the subset includes printed pages 5, 8 and 9. The table above proves sufficiency together with the full upper bound. [omit.json](omit.json) gives three additional witnesses. Removing any one of those printed pages leaves 17 pages with exact minimum 7. Restricting such a lexicon covers every smaller subset that omits the same page. This proves necessity.

For a uniformly shuffled page order the fraction of length-$n$ prefixes attaining 8 is therefore

$$\frac{\binom{n}{3}}{\binom{18}{3}}.$$

At eight pages this is $56/816$ (6.86%). At fifteen it is $455/816$ (55.76%). The verifier also counts subsets by dynamic programming on the demand sets. These are exact fractions for this finite collection. The three pages were identified after seeing the data.

**What could happen next?** Under fixed LR or RL conversion, adding positive structures cannot decrease $K$. If every head in a continuing sample has at most $D$ dependents, the all-$S$ assignment needs at most $\binom{D+2}{2}$ categories per form, one per pair of nonnegative left and right counts summing to at most $D$. The observed maximum degree is 12. A future uniform bound on degree is an additional hypothesis.

Even on the same vocabulary, two mathematical continuations fit the observations. Repeating the pages leaves $K=8$ forever. Appending one tree per step with the same root form consuming $j$ copies of another form on the left, for increasing $j$, forces pairwise incompatible root demands ending at different depths. This makes $K$ unbounded. Neither construction predicts the author's future prose. More independent documents with a fixed parser and manual checks of the extremal occurrences would test whether new demands persist.

## What the rigid comparison preserves

For each LR prefix the compiler takes the certified lexicon and builds one fixed string $h(w)$ per form. Every occurrence uses the same block, with no choice based on a neighboring form or the successful parse. An output letter is a pair (form, position within its block), assigned exactly one category. The invariant is **language membership on encoded inputs**,

$$x\in L(G)\ \Longleftrightarrow\ h(x)\in L(G_{\rm rigid}).$$

The new alphabet, longer strings and compound target matter. There is no claim of preserving the original trees or obtaining a one-valued lexicon on the original words.

1. [compile_ab.py](compile_ab.py) uses all subterms of the lexical types as nonterminals. For each possible application include the binary production $P\to Z B$ in surface order, with result $P$. Include $X\to a$ for every lexical assignment. Application results are subterms, so induction in either direction identifies the binary derivations with those of the chosen lexicon.
2. Convert to Greibach form. A continuation $C[Z,A]$ emits the right siblings on a **nonempty** climb from left child $Z$ up to $A$, in bottom-up order. Targets $A$ need only be the goal or a right child. Let $T(X,A)$ offer the empty sequence if $X=A$ and a single continuation $C[X,A]$ if there is a positive-length path. Cycles can allow both. For lexical $X\to a$, add $0\to a\,T(X,S)$ for each choice. For $P\to Z B$, add $C[Z,A]\to a\,T(X,B)\,T(P,A)$ for every valid choice. The first step up emits the subtree for $B$, then the rest of the climb. Following the leftmost leaf and decomposing the right subtrees gives these productions. Conversely a finite derivation reconstructs the indicated climb one edge at a time. No empty productions are required.
3. [rigid.py](rigid.py) implements the [Vishnikin–Okhotin construction](https://arxiv.org/pdf/2505.14559), sections 3–4, Lemmas 2–5 and Theorem 1. Productions with zero, one or two nonterminals after the letter give roles `(p,)`, `(p,q)` and `(p,q,s)` for $p\to a$, $p\to a\,q$ and $p\to a\,s\,q$. The last role consumes $s$ first. Sorted roles determine the block. The full target is `phi_atom(0)`, i.e. $0/0$ for start symbol 0. The pair experiment uses `phi_atom("S")`. Definition 2 permits a compound target.

For the final LR witness, 90 binary nonterminals, 89 binary rules and 884 continuations give 949,146 Greibach productions. The longest block has 354,433 positions. This direct construction uses **38,814,574 output letters** and **424,608,476 positions** across the observed trees, about **121,109 times** the input length. These are construction costs. We did not optimize the code or establish a minimum expansion.

The verifier checks the compiled leftmost derivations for all 3,506 tokens and computes lengths from the role lists. A nonempty list starts at length 3 and each adjacent pair of role tuples $a,b$ adds $30+2(|a|+|b|)$. The `--materialize` run additionally constructed all 600 distinct final blocks one at a time and checked their lengths. The full equivalence relies on the cited construction. No chart was run over the full expanded corpus. Small independent chart comparisons are in [test_rigid.py](test_rigid.py) and [test_valency.py](test_valency.py).

## An exhaustive check on a smaller fragment

Independently extract each maximal run of at least two adjacent kanji immediately followed by a maximal nonempty hiragana run. This is orthographic adjacency. Require the exact observed set within the cross-product of left and right forms. Missing edges count as negatives by experimental definition, with no linguistic judgment. Restrict types to $S/Q_i$ on the left and primitive $Q_i$ on the right, with disjoint alphabets and only forward application.

Each $Q_i$ defines a complete rectangle of accepted pairs. Conversely every exact rectangle cover gives a lexicon. Thus the minimum here is the least possible maximum number of rectangles incident to a vertex. [pairs.py](pairs.py) verifies the upper covers and proves the lower bounds by exhaustive search on small induced subgraphs in [pairs.json](pairs.json). A cover restricts to any induced subgraph without increasing a vertex's load. It suffices to assign one covering rectangle to each edge and shrink rectangles to the endpoints of assigned edges. This is why the search can try existing rectangles and just one fresh name at each step. An optional independent mixed-integer solver checks the entire graph.

There are 564 occurrences, 414 distinct pairs, 282 left forms and 105 right forms. The minimum rises from 1 to 2 to **3** by the fifth page. With only positive constraints this fragment would always allow 1 by using a common $Q$. Its minimum is specific to the chosen grammar and need not be monotone as missing edges appear.

The rigid encoding of the final cover uses 5,367 output letters. Chart closure checks the complete grid of 29,610 pairs, accepting **414/414** observed and rejecting **29,196/29,196** absent pairs. The cache uses 45 patterns equivalent under bijective atom renaming, preserving role order and all name equalities across blocks. This is a consistency check on the encoding, with no held-out split.

## Reproduce

From the repository root, Python 3.10+ and its standard library suffice for replay.

~~~sh
python3 -B measure_k.py --verify
python3 -B -m unittest discover -v
python3 -B measure_k.py --verify --materialize
~~~

The third command takes longer. Without `--verify` the program prints the entire report. To regenerate the prefix certificates and figure separately, use `python3 -B valency.py > new_types.json` and `python3 -B plot_k.py > new_k.svg`. To search afresh for an omission witness, remove index $p-2$ from the page list for printed page $p$, then run `discover(forest(remaining), "LR")` and verify with `check`.

The optional source stage uses one's own UTF-8 array of page strings, as described in [METHOD.md](METHOD.md). The original transcription and parser weights are excluded. Numeric replay starts after parsing. A fresh extraction may differ even if its Japanese-character fingerprint agrees, because other symbols can affect the parser. The parsing environment used CPython 3.12 and [these packages](requirements-parse.txt).

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-parse.txt
.venv/bin/python -B parse_prose.py pages.json
python3 -B pairs.py --pages pages.json
~~~

To compare with the independent optimizer, install SciPy (tested with 1.17.0) in a separate environment and run `python3 -B pairs.py --solve` there. No solver result is trusted by the offline certificate verifier.
