"""Optional independent check of all public cue labels against Japanese sources."""
import argparse
import hashlib
import json
from pathlib import Path

from growth import corpus, load
from parse_prose import parse, snapshot
from read_jp import article, canonical, fetch
from triad import FORMS


def confirm(expected, parsed):
    observed, ids = snapshot(parsed)
    if canonical(observed) != canonical(expected):
        raise ValueError("parsed structures or shared forms changed")
    # Align by position. IDs from an isolated subset differ from corpus IDs.
    local = list(ids)
    seen = set()
    for p, q in zip(expected, observed):
        for a, b in zip(p["trees"], q["trees"]):
            for (global_id, _), (subset_id, _) in zip(a, b):
                if global_id in FORMS:
                    if FORMS[global_id] != local[subset_id]:
                        raise ValueError(f"incorrect label for {global_id}")
                    seen.add(global_id)
    if FORMS.keys() - seen:
        raise ValueError(f"missing labels {sorted(FORMS.keys() - seen)}")
    return len(seen)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--fetch", action="store_true", help="download missing files")
    args = cli.parse_args()
    pages, _ = corpus()
    docs = {d["id"]: d for d in load("corpus.json")}
    texts, expected = [], []
    for key in ("160", "164", "44", "blog10", "blog27"):
        d = docs[key]
        if args.fetch:
            fetch(args.folder, d)
        data = article(args.folder, d)
        encoded = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()
        if len(data) != d["units"] or hashlib.sha256(encoded).hexdigest() != d["text_sha256"]:
            raise ValueError(f"source text differs for {key}")
        start = d["start"]-1
        expected.extend(pages[start:start+len(data)])
        texts.extend(data)
    n = confirm(expected, parse(texts))
    print(f"Verified {n} Japanese form IDs against five sources in {len(texts)} units.")


if __name__ == "__main__":
    main()
