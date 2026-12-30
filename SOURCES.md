# Sources and attribution

## KMNIST label inventory

“KMNIST Dataset” (created by CODH), adapted from “Kuzushiji Dataset” (created by NIJL and others), [doi:10.20676/00000341](https://doi.org/10.20676/00000341).

The [Center for Open Data in the Humanities (CODH)](https://codh.rois.ac.jp/kmnist/) publishes the [KMNIST project](https://github.com/rois-codh/kmnist#license). NIJL is the National Institute of Japanese Literature. [kmnist_labels.txt](kmnist_labels.txt) transcribes the ten modern hiragana labels from the [class map](https://codh.rois.ac.jp/kmnist/dataset/kmnist/kmnist_classmap.csv) into one line, omitting numeric indices and code-point columns. The program reads them as a set. This adaptation retains [Creative Commons Attribution-ShareAlike 4.0 International](https://creativecommons.org/licenses/by-sa/4.0/).

The experiment uses only this inventory as a restricted text context. It includes no KMNIST images, training or test splits, or upstream source code. It measures masked text retrieval and cannot be compared with image-classification accuracy.

**Dataset paper.** Tarin Clanuwat, Mikel Bober-Irizar, Asanobu Kitamoto, Alex Lamb, Kazuaki Yamamoto and David Ha (2018). [Deep Learning for Classical Japanese Literature](https://arxiv.org/abs/1812.01718). See [Figure 5](https://arxiv.org/pdf/1812.01718#page=3) for the ten classes.

## Japanese mathematical text

望月新一 (Shinichi Mochizuki), [宇宙際タイヒミューラー理論への誘（いざな）い《レクチャーノート版》](https://www.kurims.kyoto-u.ac.jp/~motizuki/Uchuusai%20Taihimyuuraa%20riron%20he%20no%20izanai%20%282015-02%29.pdf), Research Institute for Mathematical Sciences, Kyoto University, February 2015, pp. 2–19. The title page is excluded. The [page 11 diagnostic](https://www.kurims.kyoto-u.ac.jp/~motizuki/Uchuusai%20Taihimyuuraa%20riron%20he%20no%20izanai%20%282015-02%29.pdf#page=11) uses the printed Japanese term 両立的.

The original lecture notes remain the author's work. This repository links to the Japanese original and omits the PDF and running transcription. The KMNIST license applies to the label inventory and does not grant rights in the lecture notes.

## Experiment

Ravi Bajaj, *How much kanji context helps in Japanese mathematics?* The masking protocol, retrieval code, example sentences, numeric features and reported counts are part of this independent experiment. OpenAI Codex assisted with implementation, testing and documentation. The results describe the experiment and carry no endorsement by the source author or dataset creators.

When citing the experiment, use [CITATION.cff](CITATION.cff) and identify the commit and scoring mode. Please also credit the original text and KMNIST sources above.

## Lexical valency experiment

The separate [grammar study](KANAZAWA.md) uses the same Japanese source. It uses no KMNIST labels as grammar features. The measurements, certificate checks, compiler and chart tests are part of this repository's experiment by Ravi Bajaj, developed with assistance from OpenAI Codex.

- Makoto Kanazawa (1998), [Learnable Classes of Categorial Grammars](https://web.stanford.edu/group/cslipublications/cslipublications/site/1575860961.shtml), CSLI Publications. See also [chapter 4 of his dissertation](https://dspace.library.uu.nl/bitstream/1874/629/11/c4.pdf), especially Definition 4.36. The page-indexed statistic and the dependency-to-application conversion are choices made here.
- Maxim Vishnikin and Alexander Okhotin (2025), [Categorial grammars with unique category assignment](https://arxiv.org/abs/2505.14559), [journal version](https://doi.org/10.1007/s10849-025-09445-9). The rigid recoder implements the construction in the preprint, Definitions 2 and 6, Lemmas 2–5 and Theorem 1.
- Megagon Labs Tokyo, [GiNZA](https://github.com/megagonlabs/ginza) and [ja_ginza 5.2.0](https://pypi.org/project/ja-ginza/5.2.0/) with [spaCy](https://spacy.io/). The model metadata credits [UD Japanese BCCWJ r2.8](https://github.com/UniversalDependencies/UD_Japanese-BCCWJ), [GSK2014-A (2019)](https://www.gsk.or.jp/catalog/gsk2014-a/), [SudachiDict](https://github.com/WorksApplications/SudachiDict) and [chiVe](https://github.com/WorksApplications/chiVe). Model weights, dictionaries and training corpora are excluded.
- The optional optimizer uses [SciPy milp](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.milp.html) and HiGHS. The standard-library verification path checks the saved mathematical certificates independently.

## Wider Japanese collection

[The source inventory](corpus.json) links every record. The core uses 望月新一 (Shinichi Mochizuki), [Kyoto RIMS](https://www.kurims.kyoto-u.ac.jp/~motizuki/top-japanese.html), and posts at [新一の「心の一票」](https://plaza.rakuten.co.jp/shinichi0329/diaryall/). See [WIDER.md](WIDER.md) for coverage, exclusions and source reconstruction. The code and analysis are part of Ravi Bajaj's experiment with assistance from OpenAI Codex. The underlying documents remain the work of their authors.

Supplementary sources include [KAKEN](https://nrid.nii.ac.jp/en/nrid/1000010243106/) project reports associated with research ID 10243106, a group announcement by 望月新一 on behalf of five coauthors, and the article by 中村博昭, 玉川安騎男 and 望月新一 on the Grothendieck conjecture (source 159). The scanned texts are processed separately. The higher values after adding those materials are excluded from the main estimate.

Source processing used [PyMuPDF](https://pymupdf.readthedocs.io/), [lxml](https://lxml.de/), [Adobe-Japan1](https://github.com/adobe-type-tools/Adobe-Japan1) mappings via Poppler, Python's CP932 codec and, only for the separate OCR case, [Tesseract](https://github.com/tesseract-ocr/tesseract) with [tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast). Neither the fonts nor the model weights are distributed here.

## Murai diagram

- 村井中漸 (Murai Chūzen), 筭法童子問 (*Sanpō dōjimon*). [Kyoto University, Department of Mathematics, RB00028520](https://rmda.kulib.kyoto-u.ac.jp/item/rb00028520) lists the six-volume Kyoto imprint as 1784 and records a 辛丑 preface. The reproduced figure is traditionally dated 1781. These dates refer to different bibliographic evidence.
- David Eugene Smith and Yoshio Mikami, *A History of Japanese Mathematics* (1914), [p. 174, Fig. 37](https://upload.wikimedia.org/wikipedia/commons/3/3d/A_history_of_Japanese_mathematics_%28IA_historyofjapanes00smitiala%29.pdf#page=186), [chapter IX](https://en.wikisource.org/wiki/A_History_of_Japanese_Mathematics/Chapter_9). This earlier reproduction gives a public comparison for the diagram.
- Heinz-Otto Peitgen, Hartmut Jürgens and Dietmar Saupe, *Chaos and Fractals: New Frontiers of Science*, §2.3, p. 83, Fig. 2.25. A photograph of this figure supplied the numeric readings and provisional row labels. The repository includes a normalized [transcription](murai.json) and an independent redraw. It excludes the photograph and the book scans. [Unicode counting rods](https://www.unicode.org/charts/PDF/U1D360.pdf) supply the place-value characters.
- The masking rules, finite game, lexical encoding and [analysis](MURAI.md) are part of Ravi Bajaj’s experiment with assistance from OpenAI Codex. They are modern constructions. The historical sources supply the plate.
