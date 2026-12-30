# Murai’s triangle · how much can disappear in one round?

**Twelve of the 21 interior numerals can be erased and recovered in parallel.** There is exactly one such choice of twelve among 293,930 possibilities. Erase the interiors of rows 3, 5 and 7, counting the apex as row 0. The same number of erasures elsewhere can require six rounds.

![Two masks on the eight-row triangle. The alternating rows take one round and the mask containing a full downward path takes six.](murai.svg)

[Normalized rod numerals](murai.json) · [All budgets and game values](murai_times.csv) · [Verifier](murai.py) · [Provenance](SOURCES.md#murai-diagram)

## The digitization

The [historical plate](https://upload.wikimedia.org/wikipedia/commons/3/3d/A_history_of_Japanese_mathematics_%28IA_historyofjapanes00smitiala%29.pdf#page=186) shows eight rows of counting rods inside circles. We manually transcribed the corresponding diagram in Fig. 2.25 of *Chaos and Fractals*. The transcription normalizes each circle by place value to Unicode counting rods. For example, 𝍪𝍠 represents 21 and 𝍫𝍤 represents 35. A small circle in the units place becomes 〇. The redraw uses decimal digits for readability.

| Row | Normalized label | Decoded entries from left to right |
|---:|:---:|:---|
| 0 | unresolved | 1 |
| 1 | 商除? | 1 1 |
| 2 | 平方 | 1 2 1 |
| 3 | 立方 | 1 3 3 1 |
| 4 | 三乗 | 1 4 6 4 1 |
| 5 | 四乗 | 1 5 10 10 5 1 |
| 6 | 五乗 | 1 6 15 20 15 6 1 |
| 7 | 六乗 | 1 7 21 35 35 21 7 1 |

We keep the historical label sequence. The first two readings are unresolved or tentative. The program ignores the labels and checks all 36 numeric readings against binomial coefficients. That consistency check cannot validate individual strokes. We exclude the cursive commentary below the diagram and the separate Chinese figure on the facing page. This is a symbolic experiment without trained image recognition. It leaves the [71-source prose corpus](WIDER.md) unchanged.

## Exact minimum and maximum

Keep the two sides visible, including the apex. A round simultaneously fills every missing cell whose two parents were known at the **start** of that round. The only allowed inference is their sum. We measure parallel rounds under this rule. Arbitrary formula lookup, solving upwards and sequential updates within a round would change the task.

For an erasure set $E$, let $h$ vanish off $E$ and define

$$h(r,k)=1+\max\{h(r-1,k-1),h(r-1,k)\}\quad ((r,k)\in E).$$

Induction on the row gives the earliest possible time at each cell. Filling every available cell realizes those times simultaneously. Thus $T(E)=\max h$ is the longest consecutive path of erased cells, measured in vertices. The empty mask takes zero rounds.

For rows $0,\ldots,N$ with $N\ge 1$ and exactly $m$ erasures, the sharp bounds are

$$T_{\max}(m)=\min(m,N-1),\qquad T_{\min}(m)=\min\{t\in\mathbb Z_{\ge0}:m\le C_N(t)\},$$

$$C_N(t)=\binom N2-\sum_{j=1}^{N-1}\left\lfloor\frac{j}{t+1}\right\rfloor.$$

**Proof.** A longest possible path contains $N-1$ cells. Erase along it first and place any remaining erasures elsewhere. For the other extreme, partition the interior by fixed $k$ into downward chains of lengths $1,\ldots,N-1$. Each disjoint block of $t+1$ consecutive cells in one chain needs a visible cell. This gives the upper bound $C_N(t)$ on erasures. Attain it by keeping every $(t+1)$st interior row visible counting from the bottom, starting with the bottom as first. All chains end at the bottom, and no downward path can skip a row. Restoring extra cells handles every smaller budget. $\square$

| Allowed rounds | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Maximum erasures with that deadline | 0 | 12 | 16 | 18 | 19 | 20 | 21 |
| Masks finishing in exactly that many rounds | 1 | 15,520 | 243,825 | 551,138 | 533,862 | 412,544 | 340,262 |

Every one of the $2^{21}$ masks has equal weight in the mean $8{,}396{,}324/2{,}097{,}152\approx4.004$ rounds. The CSV also gives the histogram conditional on each budget. No sampling or stopping tolerance enters these numbers.

## Where Banach’s theorem applies

Hold visible readings fixed. On $\mathbb R^E$ define $F(x)$ by updating each erased coordinate to the sum of its parents, using visible constants wherever available. Even provisional parent values enter this numerical iteration. Use the complete weighted sup norm

$$\|x\|_*=\max_{(r,k)\in E}4^{-r}|x_{r,k}|.$$

For nonempty $E$, every parent is one row higher, hence $\|F(x)-F(y)\|_*\le(2/4)\|x-y\|_*$. Banach’s theorem gives a unique fixed point and geometric error decay. The ordinary sup norm can give a factor of two.

Here there is a stronger guarantee. Write $F(x)=b+Ax$. An entry of $A^j$ counts directed paths of $j$ edges inside $E$. For $T=T(E)>0$, $A^T=0$ and $A^{T-1}\ne0$. Thus every initial vector reaches the exact answer in at most $T$ updates, and some initial vector requires all $T$. Starting from zero suffices to witness this worst case because the actual entries are positive. The empty case is immediate. The verifier uses the equivalent time calculation with known and unknown cells. The contraction concerns reconstruction alone. It gives no convergence guarantee for random sampling or for the prose statistic $K(n)$.

## An alternating erasure game

As a separate finite experiment, fix a budget $m$ before play. Min and Max take turns erasing a single still-visible interior cell. Recovery starts only after all $m$ moves. Min wants the fewest rounds and Max the most. Both see every move.

| Erasures | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10–21 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Min starts | 0 | 1 | 2 | 2 | 3 | 3 | 4 | 4 | 5 | **5** | 6 |
| Max starts | 0 | 1 | 1 | 2 | 2 | 3 | 3 | 4 | 4 | **6** | 6 |

**Why nine is interesting.** If Max opens at $(2,1)$, any reply lies on a six-cell path from that cell. Max can finish the path in four more moves. If Min opens, Max has four moves and can build a five-cell path through Min’s first erasure. Min can hold the score to five by playing on the bottom row while space remains. If that row never fills, a path uses at most one of Min’s cells. If it fills, only three erasures lie above it. This proves both values at nine.

The program uses finite backward induction. For each threshold $t$, record the masks from which Min can force $T\le t$ with $d$ moves left. At $d=0$ test the terminal payoff. With Min to move require **some** legal successor to meet the threshold, with Max to move require **every** legal successor to meet it. Bit $b$ of a Python integer represents mask $b$. Shifting by $2^i$ tests the successor erasing cell $i$ when that bit of $b$ was clear. Count failed thresholds at the empty mask to recover each value. No infinite-game determinacy hypothesis is needed.

## Lexical valency of the local sums

Use the [repository’s finite application types](KANAZAWA.md). Each interior cell contributes one three-token tree in surface order **left parent, result, right parent**, headed by the result. Numerals of equal value share a form. The 21 trees have 63 token occurrences because neighboring sums reuse parents. This encoding is a modeling choice, independent of the Japanese labels.

| Last row included | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| Shared numeral forms, LR and RL | 1 | 2 | 2 | 2 | 2 | 2 |
| Separate result and argument forms, LR and RL | 1 | 1 | 1 | 1 | 1 | 1 |

The first tree is $(1,2,1)$. A single type per form works there. The next two trees are $(1,3,2)$ and $(2,3,1)$. A unique type for 3 would force the types of 1 and 2 to coincide in the same argument slot. But the type of 2 in the first tree must contain that of 1 as a proper subterm, impossible for finite types. This cross-form obstruction escapes a direction-prefix count alone. Two types suffice by giving arguments $S$ and results a fixed functor consuming two $S$ arguments in the chosen order and returning $S$. Splitting the roles into different forms makes that same assignment rigid. This result holds for these constructed trees and says nothing about the complexity of the accompanying Japanese prose.

## Reproduce offline

~~~sh
python3 -B murai.py --verify
python3 -B -m unittest test_murai -v
python3 -B plot_murai.py > regenerated.svg
~~~

Python 3.10+ with the standard library suffices. Run without `--verify` to print the CSV. The [tests](test_murai.py) compare every mask and both starting orders on smaller triangles with direct scalar recovery and recursive minimax. They also check the full table, both illustrated masks, malformed rods, changed input values and the general capacity construction at larger depths.
