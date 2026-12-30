# The eight-category plateau breaks

The minimum reaches **26 in both attachment orders on 30 additional mathematical PDFs alone**. The original notes and their five related editions are absent from that check. Across the main collection of 71 sources, **both orders reach 28**. The last right-first increase occurs in the final blog post. There is no evidence here for treating 28 as a ceiling, and a finite collection cannot prove divergence.

[Independent audit brief](GROK_WIDER.md) · [Source manifest](corpus.json) · [Every prefix](growth.csv) · [Certificates and results](growth.json) · [Reproduction](#reproduce)

![Minimum lexical valency rises from eight in the initial sample to 26 on adding 30 mathematical documents and 28 by the last blog post.](growth.svg)

## What changed as the sample grew?

The [original experiment](KANAZAWA.md) measured 18 pages of one February 2015 lecture text. We retained those exact numeric trees. We then appended 30 mathematical documents, five related lecture editions, two author website pages and all 33 posts from the [Rakuten archive](https://plaza.rakuten.co.jp/shinichi0329/diaryall/). We use one shared vocabulary across sources. The order groups sources for comparison. It does not represent how Mochizuki's prose changed historically.

| Cumulative input | Units | Tokens | Forms | Left first | Right first |
|---|---:|---:|---:|---:|---:|
| Original 18 pages | 18 | 3,506 | 600 | 8 | 8 |
| Add 30 other mathematical PDFs | 341 | 68,477 | 3,097 | 26 | 26 |
| Add five related lecture editions | 409 | 80,007 | 3,105 | 27 | 26 |
| Add research reflections and advice to students | 430 | 83,546 | 3,199 | 27 | 26 |
| Add all 33 blog posts | **463** | **133,706** | **5,701** | **28** | **28** |

Here $n$ counts input units. Through unit 409 it counts PDF pages. Then come 17 dated entries on one site page, four sections on another, and one unit per blog post. The chart uses retained tokens on the horizontal axis because units differ in length. The 7,666 retained trees include fragments. The parser discarded 349 multiple-root units containing 3,321 candidate tokens and another 644 empty units. These counts refer to predicted sentence units within the source pages and posts.

**Where did eight break?** Right-first reached nine on page 6 of source 210 (5,481 cumulative tokens). Left-first reached nine on page 1 of source 211 (5,666 tokens). Both were forced by なる. The final lower witnesses differ by order.

| Order | Form | Numeric ID | First prefix at 28 | New demand at that prefix |
|---|---|---:|---|---|
| Left first | 定義 | 206 | 450, [January 5, 2020](https://plaza.rakuten.co.jp/shinichi0329/diary/202001050000/) | `LLLRRRR$` |
| Right first | 対応 | 249 | 463, [January 1, 2026](https://plaza.rakuten.co.jp/shinichi0329/diary/202601010001/) | `RRRRRLLL$` |

The source, page or post, zero-based tree and token coordinates of all 56 demands can be printed with [check_28.py](check_28.py). These are structural constraints on individual forms. They do not imply that 定義 has 28 meanings.

## Does one source drive the result?

These are independently fitted subsets, with the same token identities and grammar. The four journal files are IDs 160, 162, 163 and 164, counting the four-part series as one file.

| Subset | Tokens | Left first | Right first |
|---|---:|---:|---:|
| Four machine-readable, sole-author journal files | 15,414 | 15 | 14 |
| 30 added mathematical PDFs alone | 64,971 | 26 | 26 |
| Blog alone | 50,160 | 17 | 16 |
| Main collection without five additional lecture editions | 122,176 | 27 | 27 |
| Main collection without the entire six-text lecture family | 118,670 | 27 | 27 |
| Main collection retaining only the four research updates among blog posts | 100,666 | 28 | 26 |

The last row keeps posts 20, 24, 29 and 33, classified as 研究関連の現状報告 by the archive. Both final jumps occur in research updates. Other posts nevertheless help force 28 in the right-first structure.

Deleting each of the 71 sources in turn gives the exact counts below. A website page is deleted as a whole. Each post is a separate source. These are sensitivity tests within one collection, with no assumption of independent sampling.

| Minimum after removal | Left-first deletions | Right-first deletions |
|---|---:|---:|
| 28 | 64 | 60 |
| 27 | 7 | 10 |
| 26 | 0 | 1 |

Only deleting source 170, the 2012 public lecture notes on two-dimensional group geometry, drops the right-first minimum to 26. No single deletion takes either minimum below 26.

## What is certified?

For the first $n$ units, minimize the maximum number of lexical categories assigned to any single surface form over all application-only categorial grammars that admit the supplied directed trees with one atomic goal. Every predicted dependency head consumes its dependents, nearest first on each side. LR consumes left before right, RL the reverse. Extra strings and parses may be accepted. [Definitions and lower-bound proof](KANAZAWA.md) give the full convention.

1. [prefix_bounds.py](prefix_bounds.py) counts incompatible direction sequences at each form. A root's stop marker `$` requires an atomic result. Different maximal sequences under the prefix order must have different lexical types. The original finite-term self-containment test also applies. The optional equal-slot strengthening is **off** in the reported sweep. Direct lower bounds are recomputed at every certificate endpoint.
2. [search_types.py](search_types.py) unifies candidate types with an occurs check and searches for sparse assignments of subtree results. This heuristic only proposes witnesses. [valency.py](valency.py) independently reconstructs lexical types, reduces all applications, checks every goal and counts distinct types per form. Every claimed minimum has matching bounds.
3. The minimum is monotone under adding positive structures. An upper assignment at the right endpoint of a constant lower-bound run restricts to every earlier prefix in that run. This certifies every row without trusting search failures. The first 18 units and their original witnesses are in [trees.json](trees.json) and [types.json](types.json). The extension adds [numeric trees](corpus_trees.json.gz) and [90 sparse certificates](corpus_proofs.json.gz). An additional [right-first certificate](research_proofs.json) is used by the research-post check.
4. [drop_widths.py](drop_widths.py) independently recomputes direction widths from the raw parent indices. When a deletion retains a lower bound of 28, the full assignment restricts to it. Every lower deletion result has its own checked upper certificate.

**Rigid comparison.** The same [Vishnikin–Okhotin recoding](SOURCES.md) achieves one category per output symbol on a new alphabet. For the main LR witness there are 67,643,102 Greibach productions, 2,789,658,947 output symbols and **188,677,220,788 encoded positions**. These costs depend on the chosen witness. This is a language-membership equivalence on encoded strings. The original directed trees and alphabet are not preserved.

[count_rigid.py](count_rigid.py) checks every observed compiled derivation and counts the roles without allocating the expanded text. Short tuples are deduplicated explicitly. For triples, the last continuation identifies the original lexical type and the right-child category, so sets with different last components are disjoint. For $d$ sorted roles with tuple sizes $r_i$, block length is $3+30(d-1)+4\sum_i r_i-2(r_1+r_d)$. Tests compare the grouped count with explicit role enumeration and reproduce the original 424,608,476 positions. No chart was run over the expanded collection. The separate closed-grid pair and masked retrieval tasks retain their original scopes.

## Coverage and uncertainty

The inventory starts with the author's [Japanese papers](https://www.kurims.kyoto-u.ac.jp/~motizuki/papers-japanese.html), [lectures](https://www.kurims.kyoto-u.ac.jp/~motizuki/travel-japanese.html), [research page](https://www.kurims.kyoto-u.ac.jp/~motizuki/research-japanese.html), [reflections](https://www.kurims.kyoto-u.ac.jp/~motizuki/thoughts-japanese.html), [student advice](https://www.kurims.kyoto-u.ac.jp/~motizuki/students-japanese.html) and blog. [corpus.json](corpus.json) identifies all 87 input records by URL, ID, group, order, unit count, extraction method and fingerprint. Titles serve as short labels. Source IDs are identifiers, not years. There are 71 primary records and 16 additional records.

**Coverage is incomplete.** No comprehensive bibliography of every Japanese utterance or publication was assumed. For example, the contribution to [Fumiharu Kato's book](https://www.kadokawa.co.jp/product/322209001096/) was not available as a verified full text. Unpublished correspondence, interviews reported by others, other authors' FAQs, student biographies, CVs, bare directories, photographs, unattributed event descriptions and third-party notes were excluded. The corpus counts Japanese text within mixed-language documents. Attributed posts can contain embedded quotations. They are treated as documents, with no attempt at sentence-level attribution. The term "source" denotes a file, website page or post, not an independent composition.

The supplementary sequence adds material cumulatively after the main collection. **Do not attribute 31 to clean, sole-author prose.** The change to 31 occurs only after noisy OCR enters this sequence.

| Additional material | Cumulative units | Tokens | LR | RL |
|---|---:|---:|---:|---:|
| 320 dated site notices, one site page | 783 | 139,244 | 28 | 28 |
| Ten KAKEN abstracts, fiscal 1996–2005 | 793 | 142,863 | 28 | 28 |
| Announcement on behalf of a group and a joint paper | 812 | 153,260 | 29 | 28 |
| OCR of a 31-page typeset paper with a nonstandard font | 843 | 161,628 | 31 | 31 |
| Partial transcriptions of two handwritten documents | 865 | 163,402 | 31 | 31 |

KAKEN associates these reports with the principal investigator, without a separate prose byline. The handwritten pages are approximate visual transcriptions of legible Japanese passages, with gaps and formula placeholders. Their full text and the earlier web transcription are omitted. The primary result is independent of all supplementary material.

**Extraction sensitivity.** A fresh automatic extraction from printed pages 2–19 of the original February 2015 PDF produced 3,632 tokens in 322 trees and exact minima **8 LR, 9 RL**, compared with 3,506 tokens in 239 trees and **8 LR, 8 RL** in the preserved transcription. [reextract.json](reextract.json) contains this alternative with its own local IDs. It is excluded from the cumulative run. This comparison shows that processing choices can shift the measured minimum. A stable value for these structures alone would not establish a bound on grammatical complexity in general.

## Reproduce

From the repository root, the following commands run offline with Python 3.10+ and the standard library. The full check took about two minutes on the reference CPU.

~~~sh
python3 -B check_28.py
python3 -B growth.py --verify
python3 -B -m unittest discover -v
python3 -B plot_growth.py > regenerated.svg
~~~

Use `python3 -B growth.py --search ../fresh-witnesses` to search for new certificates in a new directory. The counts for a rigid encoding can change with a different valid lexical assignment. The CSV contains the certified integers for all 865 prefixes and the simpler all-$S$ upper bound. [growth.json](growth.json) stores cumulative counts, lower witnesses, code costs and the individual deletion results. The [quick check](check_28.py) prints the source coordinates of the extremal demands without reading either result file.

### Starting from the sources

The optional reconstruction uses CPython 3.12, [the pinned Japanese parser](requirements-parse.txt), PyMuPDF 1.26.6, lxml 6.1.1 and Poppler's Adobe-Japan1 text map. The run used the map at `/usr/share/poppler/cidToUnicode/Adobe-Japan1`. To fetch a reproducible subset into a separate folder and compare its parsed structures, run

~~~sh
python3.12 -m venv ../jp-env
../jp-env/bin/python -m pip install -r requirements-parse.txt PyMuPDF==1.26.6 lxml==6.1.1
../jp-env/bin/python -B read_jp.py ../jp-sources --fetch --parse --ids 211 170 students blog20 grant1996
../jp-env/bin/python -B read_jp.py ../jp-sources --fetch --parse --baseline-pdf
~~~

[read_jp.py](read_jp.py) skips existing downloads. Omit `--fetch` to use local files and `--parse` to check just the text fingerprints for manifest sources. For a fuller source check, pass all IDs except `base`, `hand169` and `hand219`, which require the original transcription arrays. The OCR record `161` also requires Tesseract 5.5.0 with [tessdata_fast Japanese](https://github.com/tesseract-ocr/tessdata_fast/blob/main/jpn.traineddata), SHA-256 `1f5de9236d2e85f5fdf4b3c500f2d4926f8d9449f28f5394472d9e8d83b91b4d`, 300 dpi grayscale and page segmentation mode 6. Set `TESSDATA_PREFIX` to the directory containing the trained data if necessary. Source availability and live website contents can change.

- **PDFs.** Read text spans in PDF block order. Join wrapped Japanese text within blocks and preserve blank boundaries between blocks. Use direct Unicode, a font-specific [CP932 reconstruction](legacy_cid.py) or the Adobe-Japan1 glyph map according to the manifest. The CP932 map matched all 4,256 and 818 Japanese-font characters respectively in the two alternate font editions of IDs 173 and 175, after stripping ASCII spaces. This tests the shared characters. It does not validate every glyph in the other documents. For the April revision (44), only changed pages 1, 6, 7 and 17 were added. Earlier lecture editions overlap and are also tested by deletion.
- **Websites.** Divide reflections and notices at date labels and reverse the listing into oldest-first order. Select four prose sections on the student page. For each blog post, [blog_source.py](blog_source.py) isolates the article body and [blog_layout.json](blog_layout.json) restores the recorded whitespace. All 33 were checked against the individual HTML pages. KAKEN uses the Research Abstract field.
- **Validation.** Each text hash covers the UTF-8 encoding of a compact JSON list of strings with literal Unicode. The parser uses [parse_prose.py](parse_prose.py) unchanged. When checking a subset, both sides renumber forms by first appearance across all the selected pages. This tests their shared identities without requiring the other documents. PDF and Kyoto site files use the manifest ID as basename. Blog HTML uses the twelve-digit diary key. The baseline and manual transcripts use UTF-8 JSON string arrays.
- **Sharing.** Only numeric structures and certificates, source descriptions, links, checksums and short form labels are supplied. The source authors retain their works. Use the manifest, [credits](SOURCES.md) and Git commit when citing this experiment.
