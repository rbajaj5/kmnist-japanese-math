# Method and reproduction notes

## What is measured?

The input is 18 Japanese page strings, corresponding to printed pages 2–19 of the [February 2015 source](SOURCES.md). The original web extraction was cleaned of running headers, an extra page marker and generated image descriptions. It may contain transcription errors. The retained Japanese text contains 6,037 character occurrences, of which 2,870 are kanji (395 distinct). The ten KMNIST kana cover 622 occurrences (10.3%) and zero kanji.

1. Normalize Unicode to NFC. Locate maximal runs of at least two consecutive characters in U+4E00–U+9FFF **before** stripping non-Japanese separators. These are orthographic runs and can cross word boundaries.
2. Mask one run at a time. In the final-character task, keep the preceding characters of the run. For example, a whole-run mask in `左の自然数と右` leaves `左の□と右`, while a final-character mask leaves `左の自然□と右`.
3. On each side within the same page, retain the nearest 12 characters matching `[一-鿿ぁ-ゖァ-ヺー]`. Read outward from the mask, so the left side is reversed. Apply the context filter **after** fixing that window. Dropped characters are never replaced from farther away.
4. For the KMNIST condition, retain only the ten hiragana in [the label inventory](kmnist_labels.txt). Kana mode drops all kanji. Each bounded setting retains all kana plus the nearest allowed number of kanji independently on each side. The unrestricted Japanese condition keeps the entire window. Frequency mode has empty features.
5. Make binary sets of character unigrams, bigrams and trigrams, plus a marker for the closest retained character. Tag each feature by side. Form n-grams after filtering, so characters separated in the original string may become neighbors.
6. Hold out one complete page at a time. Each candidate answer must occur as a target on another page. Only masks with a candidate matching the truth enter the eligible denominator. All examples on the held page are excluded from training, including repeated answers. Other text on that page remains visible as query context.
7. Score each candidate by the highest cosine similarity to any of its training examples. Give empty vectors similarity zero. Resolve equal scores by decreasing training frequency, then Unicode string order. Count top-1 and top-5 hits and pool counts across folds.

The experiment retrieves observed labels. A kana-only query can recover a kanji answer because the answer vocabulary is unchanged. The same 917 runs give 276 unseen whole answers and 84 unseen final characters, counted by position.

## Two ways to reproduce the experiment

**Replay the recorded features.** The default [program](kanji_probe.py) recomputes every ranking without network access. No predicted ranks or hit counts enter the scorer. The saved score file is read only for comparison under `--verify`. Corpus counts and the transcription fingerprint are provenance metadata in the snapshot. They require the source transcription for independent verification.

**Start from page strings.** Provide a UTF-8 JSON list of strings in printed order, starting at page 2, with line breaks preserved and running headers removed. [example.json](example.json) demonstrates the format. The example is independent of the lecture notes.

~~~sh
python3 -B kanji_probe.py pages.json > my_scores.json
python3 -B kanji_probe.py pages.json --export my_features.json.gz > my_scores.json
python3 -B kanji_probe.py pages.json --verify
~~~

The export creates a new file and refuses to overwrite one. The last command expects the original extraction. If the fingerprint differs, compare the input edition, headers, line breaks, character normalization and transcription before comparing scores. In particular, Japanese PDF font mappings can differ across extractors. The historical transcription step cannot be recreated exactly from the supplied snapshot.

The normalized fingerprint replaces each maximal non-Japanese substring with one ASCII space, strips page margins and joins the normalized pages with line feeds before computing SHA-256 over UTF-8.

| Fingerprint | SHA-256 |
|---|---|
| Original normalized text | `8e1431ab61e710488030d1cb8b677dc2e8e7ce525389994000d78ba71db5da0a` |
| Canonical JSON inside the gzip snapshot | `285606dba88ba992dc7a312f9dbc9a25c3e3135b51c00e53859bf7b45fdaf675` |

## How the numeric replay works

[replay.json.gz](replay.json.gz) contains gzip-compressed JSON. Format 1 stores corpus metadata and one object for each task, `whole_run` and `last_character`. Each task has parallel page numbers and integer answer IDs, a list of indices for the page 11 diagnostic, and eight feature matrices. IDs preserve Unicode order within each task. Rows are sorted by page and answer, preserving the order of occurrences of an identical answer on a page. The ranker uses only labels observed outside the held page.

For each matrix, `sizes[i]` is the full number of binary features for mask $i$. A `shared` entry `[w, indices]` means that $w$ features have exactly this list of rows. Only lists spanning multiple pages are needed. Features confined to one page affect the sizes but never contribute to a cross-page intersection. Summing the weights of entries containing both $i$ and $j$ gives the intersection size for every query and training pair. No page strings, character n-gram keys or answer dictionary are distributed.

[kanji_scores.json](kanji_scores.json) reports totals and a triple `[eligible, top1, top5]` for each held-out page. A separate diagnostic ranks the three instances of 両立的 on page 11, one at a time. The unrestricted setting ranks them 4th, 36th and 3rd. With two surrounding kanji per side they rank 16th, 16th and 23rd. This example was selected for inspection and is part of the aggregate counts.

## A rounding-sensitive tie

With intersection size $c$, query size $u$ and training size $v$, cosine similarity is $c/\sqrt{uv}$. For a fixed nonempty query, the ordering is the same as for $c^2/v$. The default scorer multiplies by a common multiple of the positive training sizes and compares integers. The scale may also include query sizes, which only multiplies every candidate score by a common positive factor.

The historical implementation used floating-point division. Run it with

~~~sh
python3 -B kanji_probe.py --legacy > historical.json
~~~

For one KMNIST final-character query on page 16, $6/\sqrt{8\cdot9}$ and $4/\sqrt{8\cdot4}$ both have square $1/2$. Binary64 computes approximately 0.7071067811865476 and 0.7071067811865475. Exact ties activate the frequency and lexical rules. The page's top-5 count changes from 9 to 8 of 52, giving **152/833** instead of **153/833** overall. All top-1 counts, the other top-5 counts and the page 11 diagnostics agree. The [tests](test_kanji_probe.py) check both versions and compare the example against a separate rational-arithmetic scorer.
