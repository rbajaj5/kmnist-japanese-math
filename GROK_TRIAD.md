# Audit request · Do three context labels lower lexical valency?

Audit only this public experiment. Start from the commit containing this file. Identify the commit in your verdict. The question is whether *lakṣaṇa*, *viprakarṣa* and *ānurūpya* labels alter the minimum number of lexical categories per output form on fixed trees.

~~~sh
python3 -B check_triad.py --quick
python3 -B check_triad.py --verify
python3 -B -m unittest test_triad -v
~~~

1. Rebuild the first 463 units from [the original trees](trees.json) and [the extension](corpus_trees.json.gz). Check 71 source IDs, 7,666 trees, 133,706 positions and 5,701 input forms. Check both orders on the original material first. Verify the public [label key](triad.py) independently using [the source check](triad_source.py) if the Japanese sources and parser are available.
2. Reimplement the ±8 rule in surface order. Exclude the center, reset at each tree, retain simultaneous bits and preserve heads. Check the output digests and the vocabulary cost in [triad.csv](triad.csv). Compare the literal rename, pooled families, target-only split, follower control, narrow lexicon, both wider and narrower windows, all cue subsets and the binary flag.
3. For each entry of [the certificates](triad_proofs.json.gz), reconstruct categories using the [AB convention](KANAZAWA.md). Independently reduce every tree to the atom. Compare the largest number of distinct categories at a single output form with the prefix-incomparable path count. In VA left-first, check the shared parent and incompatible second arguments in [the report](TRIAD.md#the-extra-lower-bound). Challenge both inequalities. Failure to find a smaller grammar is insufficient.
4. Regenerate the 99 paired draws per shuffle scheme. Check preservation of the joint mask distribution by form, and by form and source in the second scheme. Count ties as matches. Verify marginal and simultaneous counts separately. Assess source clustering, adjacency, differences in effective randomization, choice of cue families, vocabulary expansion and exploratory comparisons.
5. Report a separate verdict on the numerical minima and the proposed semantic explanation. If a claim fails, give the smallest failing case, order, form and token indices, along with a reproducible check. Do the three separate bits add anything over one flag? Could unrelated nearby vocabulary yield the same reduction?

The scope is a fixed positive sample of Japanese application trees. Keep conclusions about semantic understanding, predictive generalization and mathematical arguments separate from lexical valency.
