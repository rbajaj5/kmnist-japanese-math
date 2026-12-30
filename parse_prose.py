"""Optional input stage. Parse the locally supplied Japanese page strings."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from kanji_probe import clean, JAPANESE


def blocks(text):
    """One document per paragraph. No joining across page or blank-line breaks."""
    text = re.sub(r"\\\[.*?\\\]", " Ｘ ", clean(text), flags=re.S)
    text = re.sub(r"\\\(.*?\\\)", " Ｘ ", text, flags=re.S)
    for block in re.split(r"\n\s*\n", text):
        block = " ".join(block.replace("**", "").split())
        if re.search("[ぁ-ゖ]", block):
            yield block


def contract(sentence):
    """Induce a Japanese surface-token tree and check projectivity."""
    words = [t for t in sentence if JAPANESE.search(t.text)
             and t.pos_ not in {"PUNCT", "SPACE", "SYM"}]
    if not words:
        return "empty", []
    idx = {w.i: j for j, w in enumerate(words)}
    rows = []
    for w in words:
        parent = -1
        for ancestor in w.ancestors:
            if ancestor.i in idx:
                parent = idx[ancestor.i]
                break
        rows.append((w.text, w.pos_, parent))
    if sum(t[2] == -1 for t in rows) != 1:
        return "forest", rows
    # Each subtree of a projective tree spans an interval.
    spans = [[] for _ in rows]
    for j in range(len(rows)):
        i = j
        while i >= 0:
            spans[i].append(j)
            i = rows[i][2]
    if any(s[-1] - s[0] + 1 != len(s) for s in spans):
        return "nonprojective", rows
    return "keep", rows


def parse(pages):
    import spacy
    parser = spacy.load("ja_ginza")
    for text in pages:
        stats, trees = Counter(), []
        for block in blocks(text):
            for sent in parser(block).sents:
                status, rows = contract(sent)
                stats[status] += 1
                stats["excluded_tokens"] += 0 if status == "keep" else len(rows)
                if status == "keep":
                    trees.append(rows)
        yield dict(stats), trees


def snapshot(parsed):
    """Only IDs, within-tree parent indices and aggregate inclusion counts."""
    vocabulary = {}
    out = []
    for stats, trees in parsed:
        numeric = []
        for tree in trees:
            numeric.append([[vocabulary.setdefault(w, len(vocabulary)), parent]
                            for w, _, parent in tree])
        out.append({"counts": stats, "trees": numeric})
    return out, vocabulary


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pages", type=Path, help="local UTF-8 JSON array of pages")
    ap.add_argument("--out", type=Path, help="write a new snapshot instead of verifying")
    args = ap.parse_args()
    data, vocab = snapshot(parse(json.loads(args.pages.read_text(encoding="utf-8"))))
    if not args.out and vocab.get("論") != 267:
        raise SystemExit("Form 267 differs from the recorded surface form.")
    if args.out:
        with args.out.open("x", encoding="utf-8") as f:
            f.write(json.dumps(data, separators=(",", ":")) + "\n")
    elif data != json.loads(Path(__file__).with_name("trees.json").read_text(encoding="utf-8")):
        raise SystemExit("Different parse. Check source, model and dependency versions.")
    else:
        print("Verified all retained trees and exclusion counts.")
