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
