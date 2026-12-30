# Independent audit request

Please audit the lexical valency experiment in [rbajaj5/kmnist-japanese-math](https://github.com/rbajaj5/kmnist-japanese-math). Record the exact commit you read. Read [KANAZAWA.md](KANAZAWA.md), [SOURCES.md](SOURCES.md) and the code. Treat [k_results.json](k_results.json) as a claim to check. No external accounts or credentials are required.

~~~sh
git clone https://github.com/rbajaj5/kmnist-japanese-math.git
cd kmnist-japanese-math
git rev-parse HEAD
python3 -B measure_k.py --verify
python3 -B -m unittest discover -v
python3 -B measure_k.py --verify --materialize
~~~

1. Derive the two sets of directed application structures independently from [trees.json](trees.json). Check the handling of root goals, nonroot prefixes and projectivity. Distinguish acceptance of positive structures from learning an exact string language.
2. Try to beat the claimed lower bounds. In particular check the eight demands at form 267, and whether the reverse-order parent and child at indices 1636 and 1631 really force a finite-type contradiction. Rebuild the upper lexicons from [types.json](types.json) without using the discovery heuristic. Check the maximum lexical load and root reductions on all 36 inputs.
3. Test the necessary-and-sufficient page condition using [omit.json](omit.json) and the three-page lower bound. Recompute the fractions for shuffled prefixes. Look for selection effects, dependence on automatic parsing and any unjustified inference about infinity.
4. Compare [compile_ab.py](compile_ab.py) with independent AB parsing on small examples, especially left recursion, positive-length self paths, mixed application directions and two pending nonterminals. Check the ordered roles, switches, fresh names and target conventions in [rigid.py](rigid.py) against [Vishnikin and Okhotin](https://arxiv.org/pdf/2505.14559). Verify the block lengths, the fixed letter mapping and the boundary between tested derivations and theorem-based claims.
5. Check the grammar restriction in [pairs.py](pairs.py), exact rectangle covers and lower obstructions. Test the two-sided chart comparison and the validity of caching modulo primitive renaming. Try to find an accepted missing edge or a rejected observed edge.
6. Separate what you actually ran, proved or inspected from what you could not check. The numeric data do not independently validate the transcription or parser accuracy. For each defect, give a minimal counterexample or file and line, severity and impact on the conclusions. State which claims survive.
