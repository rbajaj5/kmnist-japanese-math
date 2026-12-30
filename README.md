# How much kanji context helps in Japanese mathematics?

A leave-one-page-out experiment on 18 pages of Japanese mathematical prose. Can we recover a masked sequence of kanji from the characters around it?

Keeping **two nearby kanji per side** alongside kana raised whole-run top-1 retrieval from **88 to 143 of 641** eligible masks (13.7% to 22.3%). The ten hiragana from the KMNIST class map alone gave **11 of 641** (1.7%). The experiment uses those ten labels as a text filter. It assumes perfect character recognition and uses no images, OCR or neural model.

## Which six words preserve 25/24?

Among the 32,768 subsets of the best 15-word draw, the unique smallest set reaching **25 left-first and 24 right-first** is **れる, 話題, これ, 曲面, 対し, 全体**. Every one of the 512 sets containing all six succeeds under both tagging rules. The other 32,256 require at least 25 right-first. A single occurrence of し also explains why an eight-token window is necessary here.

[Proof and examples](SUBSETS.md) · [All subsets](subsets.csv.gz) · [Grok audit instructions](GROK_SUBSETS.md)

~~~sh
python3 -B subsets.py --verify
~~~

## How often do 15 random Japanese words reach 25/26?

With 1,273 cue occurrences held fixed, **43 of 10,000** sets matched or improved on the original cues when each word's frequency could vary by 10%. There were **25 ties** and **18 improvements**, including one result of **25/24**. The closest-frequency rule gave **0 of 10,000** and forced four words into every draw. A single nearby-cue flag gave the same classifications as three family bits.

[Results and examples](MATCHED.md) · [All 20,000 draws](matched_draws.csv.gz) · [Exact fits](matched_fits.csv) · [Grok audit instructions](GROK_MATCHED.md)

~~~sh
python3 -B check_matched.py --verify
~~~

## Do Sanskrit context labels reduce the maximum?

Renaming 定義, 距離 and 対応 as *lakṣaṇa*, *viprakarṣa* and *ānurūpya* leaves **28/28** unchanged on the 71-source corpus. Tagging words by which cue families occur within eight tokens gives **25/26**. A single flag for any nearby cue matches that result with 778 fewer forms. The reduction depends on splitting the vocabulary by context. The three separate labels add no further reduction in this comparison.

[Results and proof](TRIAD.md) · [All 214 cases](triad.csv) · [Grok audit instructions](GROK_TRIAD.md)

~~~sh
python3 -B check_triad.py --quick
python3 -B check_triad.py --verify
~~~

## How fast can a damaged Japanese arithmetic diagram be recovered?

In [Murai’s eight-row triangle](MURAI.md), exactly **one of 293,930** ways to hide twelve interior entries permits recovery in one parallel round. Others require six. We checked all 2,097,152 masks, solved an alternating erasure game and measured lexical valency on local sums separately from the prose corpus.

[Rod numerals](murai.json) · [Minimum, maximum and game values](murai_times.csv) · [Fixed-point proof](MURAI.md#where-banachs-theorem-applies) · [Verifier](murai.py)

~~~sh
python3 -B murai.py --verify
~~~

## Does the minimum keep growing?

The 18-page plateau at **8** breaks. The 30 additional mathematical PDFs alone require **26** categories per form at the maximum. Both attachment orders reach **28** on 133,706 tokens from 71 sources. Removing any one source leaves the minimum at 26 or higher. The entire finite sample leaves divergence open.

[Extended results and figure](WIDER.md) · [Source coverage](corpus.json) · [Prefix data](growth.csv) · [Grok audit instructions](GROK_WIDER.md)

~~~sh
python3 -B check_28.py
python3 -B growth.py --verify
~~~

## How many categories does each word need?

A second experiment uses the same pages. On 239 automatically parsed trees, the smallest maximum number of categories per word form reached **8** after eight pages with left dependents attached first, or fifteen with right dependents first. A fixed recoding achieves **1 per output letter** by changing the alphabet and expanding 3,506 tokens to 424,608,476 positions. The observed plateau leaves asymptotic growth open.

[Results, figure and proof](KANAZAWA.md) · [All 18 prefixes](k_results.json) · [Grok audit request](GROK_K.md)

~~~sh
python3 -B measure_k.py --verify
~~~

## Reproduce the masked retrieval scores

Use Python 3.10 or later. The standard library is sufficient. After cloning, all checks run offline.

~~~sh
git clone https://github.com/rbajaj5/kmnist-japanese-math.git
cd kmnist-japanese-math
python3 -B kanji_probe.py --verify
python3 -B -m unittest discover -v
~~~

The first Python command recomputes rankings for both tasks, all eight context settings and all 18 folds from [numeric features](replay.json.gz). It compares the results with [kanji_scores.json](kanji_scores.json). A successful run prints `Verified all exact scores, per-page counts and page 11 ranks.`

To print a full report or try the pipeline on [three original example pages](example.json), run

~~~sh
python3 -B kanji_probe.py
python3 -B kanji_probe.py example.json
~~~

## Results

Each row uses the same masks and the same training vocabulary within a task. Entries count correct answers. **Whole** hides an entire kanji run. **Final** leaves the prefix visible and hides only the last character.

| Context | Whole top 1 / 641 | Whole top 5 / 641 | Final top 1 / 833 | Final top 5 / 833 |
|---|---:|---:|---:|---:|
| Training frequency | 21 | 49 | 72 | 177 |
| KMNIST ten kana | 11 | 46 | 67 | 152 |
| All kana | 88 | 171 | 126 | 261 |
| Kana + nearest 1 kanji per side | 129 | 193 | 241 | 386 |
| Kana + nearest 2 per side | **143** | 213 | 259 | **420** |
| Kana + nearest 4 per side | 133 | **215** | **265** | 416 |
| Kana + nearest 8 per side | 123 | 208 | 232 | 391 |
| All kana and kanji | 124 | 210 | 234 | 388 |

Both tasks start with 917 positions. The training pages contain the answer for 641 whole runs and 833 final characters. Counting every unseen answer as a miss gives 143/917 (15.6%) for the best observed whole-run top-1 setting. That setting beat kana alone on 14 pages, tied on one and lost on three.

The additional context budgets were tried after the initial comparison. These results describe one document and do not establish an optimal window for other authors or domains. Recovering a string gives no evidence that the model understands its mathematical meaning.

[Method, snapshot format and rounding check](METHOD.md) · [Text and dataset credits](SOURCES.md) · [Citation](CITATION.cff)

## Source and scope

The text comes from Shinichi Mochizuki’s [February 2015 Japanese lecture notes](https://www.kurims.kyoto-u.ac.jp/~motizuki/Uchuusai%20Taihimyuuraa%20riron%20he%20no%20izanai%20%282015-02%29.pdf), pp. 2–19. The original web transcription and PDF are excluded. The numeric snapshot reproduces scoring exactly. Running the text pipeline on another extraction can change the results.

The ten labels come from the [KMNIST project](https://github.com/rois-codh/kmnist). “KMNIST Dataset” (created by CODH), adapted from “Kuzushiji Dataset” (created by NIJL and others), [doi:10.20676/00000341](https://doi.org/10.20676/00000341). The [label inventory](kmnist_labels.txt) is shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
