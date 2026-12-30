"""Page-held-out masked kanji retrieval from text or numeric features."""

import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from math import lcm, sqrt
from pathlib import Path
import re
from unicodedata import normalize

ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT / "replay.json.gz"
SCORES = ROOT / "kanji_scores.json"
TASKS = ("whole_run", "last_character")
# Ten kana copied from the CODH label map. See SOURCES.md for CC BY-SA 4.0.
KMNIST = frozenset((ROOT / "kmnist_labels.txt").read_text(encoding="utf-8").strip())
KANJI_RUN = re.compile(r"[一-鿿]{2,}")
JAPANESE = re.compile(r"[一-鿿ぁ-ゖァ-ヺー]")
HAN = re.compile(r"[一-鿿]")
BUDGETS = {"kana": 0, "kanji_1": 1, "kanji_2": 2, "kanji_4": 4, "kanji_8": 8}
MODES = ("frequency", "kmnist", *BUDGETS, "japanese")


def clean(s):
    s = re.sub(r"<visual_element\b.*?</visual_element>", "", s, flags=re.S)
    s = re.sub(r"<[^>\n]*>", " ", s) if "<td" in s else s
    return normalize("NFC", s)


def features(left, right, mode):
    """Sets of sided character n-grams. Width is fixed BEFORE filtering."""
    if mode not in MODES:
        raise ValueError("unknown feature set")
    if mode == "frequency":
        return frozenset()
    out = set()
    for side, text in enumerate((left[::-1][:12], right[:12])):
        if mode == "kmnist":
            text = "".join(c for c in text if c in KMNIST)
        if mode in BUDGETS:
            remaining = BUDGETS[mode]
            kept = []
            for c in text:
                if HAN.fullmatch(c):
                    if not remaining:
                        continue
                    remaining -= 1
                kept.append(c)
            text = "".join(kept)
        if text:
            out.add((side, "^", text[0]))
        for width in (1, 2, 3):
            for k in range(len(text)-width+1):
                out.add((side, width, text[k:k+width]))
    return frozenset(out)


def records(pages, task):
    """The target string and its position do not enter the feature vector."""
    if task not in ("whole_run", "last_character"):
        raise ValueError("unknown masking task")
    for page, text in enumerate(pages, start=2):
        for m in KANJI_RUN.finditer(text):
            cut = m.start() if task == "whole_run" else m.end()-1
            left = "".join(JAPANESE.findall(text[:cut]))[-12:]
            right = "".join(JAPANESE.findall(text[m.end():]))[:12]
            yield page, text[cut:m.end()], left, right


def make_matrix(vectors, pages):
    """Keep norms and shared feature incidences. Discard every feature key."""
    postings = defaultdict(list)
    for i, v in enumerate(vectors):
        for feature in v:
            postings[feature].append(i)
    # A feature confined to one page changes norms but no cross-page overlap.
    patterns = Counter(tuple(group) for group in postings.values()
                       if pages[group[0]] != pages[group[-1]])
    return {"sizes": [len(v) for v in vectors],
            "shared": [[weight, list(group)] for group, weight in sorted(patterns.items())]}


def prepare(raw_pages):
    """Produce a text-free input to the ranker for each task and mode."""
    if not isinstance(raw_pages, list) or len(raw_pages) < 2 or not all(
            isinstance(s, str) for s in raw_pages):
        raise ValueError("expected a JSON array of at least two page strings")
    pages = [clean(s) for s in raw_pages]
    chars = JAPANESE.findall("".join(pages))
    kanji = list(filter(HAN.fullmatch, chars))
    canonical = [re.sub(r"[^一-鿿ぁ-ゖァ-ヺー]+", " ", p).strip() for p in pages]
    meta = {"pages": len(pages), "jp_characters": len(chars), "kanji": len(kanji),
            "kanji_types": len(set(kanji)),
            "kmnist_supported_instances": sum(c in KMNIST for c in chars),
            "kanji_in_kmnist": len(set(kanji) & KMNIST),
            "normalized_sha256": sha256("\n".join(canonical).encode("utf-8")).hexdigest()}
    packet = {"format": 1, "corpus": meta}
    for task in TASKS:
        rows = list(records(pages, task))
        # Sort by page and answer. Stable order within an answer preserves the
        # ordering of the three diagnostics without preserving sentence order.
        rows.sort(key=lambda row: row[:2])
        ids = {s: i for i, s in enumerate(sorted({r[1] for r in rows}))}
        page_ids = [p for p, *_ in rows]
        task_data = {"page": page_ids, "answer": [ids[r[1]] for r in rows],
                     "focus": [i for i, r in enumerate(rows) if task == "whole_run"
                               and r[:2] == (11, "両立的")], "modes": {}}
        for mode in MODES:
            vectors = [features(left, right, mode) for _, _, left, right in rows]
            task_data["modes"][mode] = make_matrix(vectors, page_ids)
        packet[task] = task_data
    return packet


def evaluate(data, mode, legacy=False):
    """Compute pagewise hit counts using only integer feature incidences."""
    pages, answers = data["page"], data["answer"]
    matrix = data["modes"][mode]
    sizes = matrix["sizes"]
    index = [[] for _ in pages]
    for weight, group in matrix["shared"]:
        for i in group:
            index[i].append((weight, group))
    counts = Counter(answers)
    per_page = defaultdict(Counter)
    for p, a in zip(pages, answers):
        per_page[p][a] += 1
    train = {p: counts - held for p, held in per_page.items()}
    # Query size is constant across a ranking. Compare squared cosine
    # exactly using a common denominator for the training vector sizes.
    scale = lcm(*(size or 1 for size in set(sizes)))
    multipliers = [scale // (size or 1) for size in sizes]
    results = {str(p): [0, 0, 0] for p in sorted(train)}
    focus = []
    for i, (page, truth) in enumerate(zip(pages, answers)):
        freq = train[page]
        if not freq[truth]:
            continue
        overlaps = defaultdict(int)
        for weight, group in index[i]:
            for j in group:
                if pages[j] != page:
                    overlaps[j] += weight
        best = defaultdict(int)
        for j, matches in overlaps.items():
            if legacy:
                score = matches / sqrt(sizes[i] * sizes[j])
            else:
                score = matches * matches * multipliers[j]
            best[answers[j]] = max(best[answers[j]], score)
        # These IDs preserve Unicode order, but the label strings are absent.
        rank = sorted(freq, key=lambda a: (-best[a], -freq[a], a))
        if i in data["focus"]:
            focus.append(rank.index(truth) + 1)
        hits = results[str(page)]
        hits[0] += 1
        hits[1] += rank[0] == truth
        hits[2] += truth in rank[:5]
    n, hit, top5 = map(sum, zip(*results.values())) if results else (0, 0, 0)
    out = {"eligible": n, "top1": hit, "top5": top5, "by_page_n_top1_top5": results}
    if focus:
        out["p11_compatibility_ranks"] = focus
    return out


def score(packet, legacy=False):
    if packet["format"] != 1:
        raise ValueError("unsupported feature snapshot")
    out = {**packet["corpus"], "scoring": "binary64" if legacy else "exact"}
    for task in TASKS:
        data = packet[task]
        out[task] = {"all_positions": len(data["page"]),
                     "modes": {m: evaluate(data, m, legacy) for m in MODES}}
    return out


def run(raw_pages, legacy=False):
    return score(prepare(raw_pages), legacy)


def encode(packet):
    """Canonical JSON bytes, independent of gzip headers."""
    return json.dumps(packet, sort_keys=True, separators=(",", ":")).encode("ascii")


def read_snapshot():
    with gzip.open(SNAPSHOT, "rt", encoding="ascii") as stream:
        return json.load(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", type=Path, nargs="?", help="optional JSON list of page strings")
    parser.add_argument("--verify", action="store_true", help="check all saved exact counts")
    parser.add_argument("--legacy", action="store_true", help="original floating-point ranking")
    parser.add_argument("--export", type=Path, help="write a new numeric .json.gz snapshot")
    args = parser.parse_args()
    if args.legacy and args.verify:
        parser.error("--verify compares the exact scorer only")
    if args.export and not args.pages:
        parser.error("--export requires page strings")
    if args.pages:
        packet = prepare(json.loads(args.pages.read_text(encoding="utf-8")))
    else:
        packet = read_snapshot()
    if args.export:
        with args.export.open("xb") as f:
            f.write(gzip.compress(encode(packet), compresslevel=9, mtime=0))
    result = score(packet, args.legacy)
    if args.verify:
        expected = json.loads(SCORES.read_text(encoding="utf-8"))
        if result["normalized_sha256"] != expected["normalized_sha256"]:
            raise SystemExit("Different source transcription. Run without --verify to inspect it.")
        if result != expected:
            raise SystemExit("Score mismatch. Run without --verify to inspect it.")
        print("Verified all exact scores, per-page counts and page 11 ranks.")
    else:
        print(json.dumps(result, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
