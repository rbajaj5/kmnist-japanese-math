"""Optional source reconstruction. Network retrieval is opt-in."""
import json
from pathlib import Path
import re
import subprocess
import os

from legacy_cid import decode

JP = r"一-鿿ぁ-ゖァ-ヺー"
JOINS = re.compile(rf"(?<=[{JP}])[ \n]+(?=[{JP}])")
DATES = re.compile(r"20\d\d年\d\d月\d\d日")


def source_pdf(path, method, cidfile="/usr/share/poppler/cidToUnicode/Adobe-Japan1"):
    import fitz
    table = {}
    if method == "japan1":
        table = {i: chr(int(u, 16)) for i, u in
                 enumerate(Path(cidfile).read_text().splitlines()) if int(u, 16) and i > 32}

    def text(span):
        if method == "cp932":
            return decode(span)
        if method == "japan1" and span["font"].startswith(("IPAex", "Koz")):
            return span["text"].translate(table)
        return span["text"]

    result = []
    with fitz.open(path) as doc:
        for page in doc:
            if method.startswith("ocr"):
                png = page.get_pixmap(dpi=int(method[3:]), colorspace=fitz.csGRAY).tobytes()
                raw = subprocess.run(["tesseract", "stdin", "stdout", "-l", "jpn", "--psm", "6"],
                                     input=png, check=True, capture_output=True,
                                     env=dict(os.environ, OMP_THREAD_LIMIT="1")).stdout.decode()
                result.append(JOINS.sub("", raw))
                continue
            paragraphs = []
            for block in page.get_text("dict")["blocks"]:
                lines = ["".join(text(s) for s in line["spans"]) for line in block.get("lines", [])]
                merged = JOINS.sub("", "\n".join(lines)).strip()
                if merged:
                    paragraphs.append(merged)
            result.append("\n\n".join(paragraphs))
    return result


def website(path, method):
    from lxml import html
    root = html.fromstring(Path(path).read_bytes().decode("cp932", "replace"))
    for e in root.xpath("//style|//script"):
        e.drop_tree()
    for e in root.xpath("//br"):
        e.tail = "\n" + (e.tail or "")
    lines = [x.strip() for x in root.text_content().splitlines() if x.strip()]
    if method == "advice":
        if not lines[114].startswith("私の研究") or not lines[97].startswith("なお、仮に"):
            raise ValueError("site changed, inspect the sections before proceeding")
        return [JOINS.sub("", "\n".join(lines[a-1:b]))
                for a, b in [(115, 124), (14, 47), (98, 114), (6, 13)]]
    starts = [i for i, line in enumerate(lines) if DATES.fullmatch(line)]
    stops = starts[1:] + [len(lines)]
    return [JOINS.sub("", "\n".join(lines[a+1:b])) for a, b in reversed(list(zip(starts, stops)))]


def article(folder, d):
    """Use local files only. The manifest supplies names, links and hashes."""
    key, method = d["id"], d["method"]
    if method in ("baseline", "transcription"):
        return json.loads((folder / (key+".json")).read_text(encoding="utf-8"))
    if method == "blog":
        import blog_source
        layout = json.loads(blog_source.LAYOUT.read_text())
        code = d["url"].rstrip("/").split("/")[-1]
        raw = (folder / (code+".html")).read_text(encoding="utf-8")
        return [blog_source.reconstruct(raw, layout["spaces"], layout["posts"][code])]
    if method == "kaken":
        from lxml import html
        root = html.fromstring((folder / (key+".html")).read_text(encoding="utf-8"))
        p = root.xpath("//th[contains(.,'Research Abstract')]/following-sibling::td/p")[0]
        return ["\n".join(p.itertext()).strip()]
    if method in ("advice", "dated"):
        return website(folder / (key + ".html"), method)
    data = source_pdf(folder / (key + ".pdf"), method)
    return [data[i-1] for i in d["pages"]] if "pages" in d else data


def canonical(pages):
    """Renumber first appearances, so a subset requires no outside word key."""
    ids, result = {}, []
    for p in pages:
        counts = dict(p["counts"])
        counts.setdefault("keep", 0)
        trees = [[[ids.setdefault(x, len(ids)), h] for x, h in t] for t in p["trees"]]
        result.append(dict(counts=counts, trees=trees))
    return result


def fetch(folder, d):
    from urllib.request import urlopen
    import time
    url, method, key = d["url"], d["method"], d["id"]
    if method in ("baseline", "transcription"):
        return
    if not url.startswith(("https://www.kurims.kyoto-u.ac.jp/~motizuki/",
                           "https://plaza.rakuten.co.jp/shinichi0329/diary/",
                           "https://kaken.nii.ac.jp/report/")):
        raise ValueError("unexpected origin")
    name = key + (".pdf" if url.endswith(".pdf") else ".html")
    if method == "blog":
        name = url.rstrip("/").split("/")[-1]+".html"
    dest = folder / name
    if dest.parent != folder or not re.fullmatch(r"[a-z0-9]+[.](html|pdf)", name):
        raise ValueError("bad file name")
    if not dest.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with urlopen(url, timeout=60) as r:
            data = r.read()
        with dest.open("xb") as handle:
            handle.write(data)
        time.sleep(1)


if __name__ == "__main__":
    import argparse
    from hashlib import sha256
    from growth import load, corpus
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--ids", nargs="+", help="restrict to these manifest IDs")
    parser.add_argument("--parse", action="store_true", help="also check GiNZA trees")
    parser.add_argument("--fetch", action="store_true", help="download missing public sources into folder")
    parser.add_argument("--baseline-pdf", action="store_true",
                        help="check a fresh extraction of base.pdf against reextract.json")
    args = parser.parse_args()
    docs = load("corpus.json")
    if args.baseline_pdf:
        if args.fetch:
            fetch(args.folder, dict(docs[0], method="japan1"))
        data = source_pdf(args.folder / "base.pdf", "japan1")[1:]
        if not args.parse:
            raise SystemExit("also pass --parse for the alternate baseline")
        from parse_prose import parse, snapshot
        observed, _ = snapshot(parse(data))
        if canonical(observed) != canonical(load("reextract.json")["pages"]):
            raise SystemExit("fresh baseline differs")
        print("Verified the alternate 18-page PDF extraction.")
        raise SystemExit(0)
    wanted = set(args.ids or [d["id"] for d in docs])
    if wanted - {d["id"] for d in docs}:
        raise SystemExit("unknown manifest ID")
    pages, _ = corpus()
    expected, texts = [], []
    for d in docs:
        if d["id"] not in wanted:
            continue
        if args.fetch:
            fetch(args.folder, d)
        strings = article(args.folder, d)
        encoded = json.dumps(strings, ensure_ascii=False, separators=(",", ":")).encode()
        if len(strings) != d["units"] or sha256(encoded).hexdigest() != d["text_sha256"]:
            raise SystemExit(f"Text mismatch in {d['id']}")
        texts.extend(strings)
        start = d["start"]-1
        expected.extend(pages[start:start+d["units"]])
    print(f"Verified {len(wanted)} source records containing {len(texts)} units.")
    if args.parse:
        from parse_prose import parse, snapshot
        observed, _ = snapshot(parse(texts))
        if canonical(observed) != canonical(expected):
            raise SystemExit("Retained trees, form identities or exclusion counts differ")
        print("Verified the selected parses and their shared form identities.")
