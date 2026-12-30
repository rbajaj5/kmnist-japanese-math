# Independent audit of the 71-source extension

Please audit [rbajaj5/kmnist-japanese-math](https://github.com/rbajaj5/kmnist-japanese-math). Record the commit SHA. Read [WIDER.md](WIDER.md), [corpus.json](corpus.json) and [the original grammar convention](KANAZAWA.md). Try to falsify the claims using independent calculations. Keep the 71-source main collection separate from the 16 supplementary records.

~~~sh
git clone https://github.com/rbajaj5/kmnist-japanese-math.git
cd kmnist-japanese-math
git rev-parse HEAD
python3 -B check_28.py
python3 -B growth.py --verify
python3 -B -m unittest discover -v
~~~

1. Starting from [the original trees](trees.json) and [new numeric trees](corpus_trees.json.gz), independently reconstruct left and right counts from parent indices. Check root markers and prefix incomparability. Try a grammar with 27 types per form at unit 463. Inspect the contribution of forms 206 and 249. Distinguish lexical category count from senses or information content.
2. Independently apply the [sparse certificates](corpus_proofs.json.gz). Count the maximum categories per form and check every reduction. Is the argument extending a right-end certificate backward within a constant lower-bound interval valid? Compare the resulting series with [growth.csv](growth.csv) and try to find any mismatch.
3. Check all 142 single-source deletions, the five subset controls in [growth.json](growth.json) and the [research-post restriction](check_28.py). Identify any leakage across removed texts or any false assumption of independent documents. Recompute the estimate on the 30 other mathematical PDFs alone.
4. Audit the grouped rigid-code count against [the original compiler](compile_ab.py) on small lexicons. Check collisions, ordered endpoints, the change of alphabet and target, and which language-equivalence claims require the cited theorem.
5. Inspect source fidelity before interpreting the result linguistically. Compare both versions of the initial 18 pages. Sample the original Japanese PDFs, especially high-degree roots. Separate layout and formula effects, quotations, OCR, joint authorship and incomplete transcription. Do the results establish growth past eight? Do they determine an infinite limit?

Report each issue with a reproducible counterexample or precise file reference. List checks performed, checks unavailable to you and claims surviving scrutiny. A passing test suite alone does not validate the automatic Japanese parses.
