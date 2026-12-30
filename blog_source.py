"""Verify or rebuild the 33 ordered Rakuten post bodies from public HTML.

Use --html DIR for local copies named YYYYMMDDNNNN.html, or --fetch for
the canonical public URLs. Output is optional. Keep any full text outside
the repository. The source of the post list is the author's archive at
https://plaza.rakuten.co.jp/shinichi0329/diaryall/
"""
import argparse
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.request import urlopen

LAYOUT = Path(__file__).with_name("blog_layout.json")
BASE = "https://plaza.rakuten.co.jp/shinichi0329/diary/"


class Body(HTMLParser):
    """Take only the rendered characters of the post, including anchor labels."""
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "div" and (self.depth or "dText" in dict(attrs).get("class", "").split()):
            self.depth += 1
        if self.depth and tag == "hr":
            self.parts.append("***")  # Horizontal rule in the original text extraction

    def handle_endtag(self, tag):
        if self.depth and tag == "div":
            self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            self.parts.append(data)


def reconstruct(html, spaces, item):
    """Restore only whitespace, including paragraph boundaries, then check SHA-256."""
    parser = Body()
    parser.feed(html)
    parser.close()
    letters = re.sub(r"[\s\u200b-\u200f\ufeff]", "", "".join(parser.parts))
    parts, start = [], 0
    # Each pair records the number of nonspace characters since the last
    # break and the index of the original whitespace string. No prose is stored.
    for length, code in item["runs"]:
        stop = start + length
        if not spaces[code].isspace() or not start < stop <= len(letters):
            raise ValueError("Invalid spacing record or incomplete post")
        parts.extend((letters[start:stop], spaces[code]))
        start = stop
    body = "".join(parts) + letters[start:]
    if sha256(body.encode("utf-8")).hexdigest() != item["sha256"]:
        raise ValueError("Post changed or HTML extraction differs")
    return body


def rebuild(directory):
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    for key, item in sorted(layout["posts"].items()):
        if not re.fullmatch("[0-9]{12}", key):
            raise ValueError("Invalid post ID")
        url = BASE + key + "/"
        if directory is None:
            with urlopen(url, timeout=45) as response:
                html = response.read().decode("utf-8")
            time.sleep(1)
        else:
            html = (directory / (key + ".html")).read_text(encoding="utf-8")
        try:
            body = reconstruct(html, layout["spaces"], item)
        except ValueError as exc:
            raise ValueError(f"{url} {exc}") from exc
        date = f"{key[:4]}-{key[4:6]}-{key[6:8]}"
        title = unescape(re.search(r"<title>(.*?) \| 新一の", html)[1]).strip()
        category = unescape(re.search(r"カテゴリ：<a [^>]*>([^<]+)</a>", html)[1])
        yield dict(date=date, url=url, category=category, title=title, body=body)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--html", type=Path)
    group.add_argument("--fetch", action="store_true")
    ap.add_argument("--output", type=Path, help="new local JSON file, including full post bodies")
    args = ap.parse_args()
    result = list(rebuild(args.html))
    if args.output:
        with args.output.open("x", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False)
    print(f"Verified {len(result)} posts and {sum(len(p['body']) for p in result):,} characters.")
