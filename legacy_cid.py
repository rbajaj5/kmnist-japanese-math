"""Reconstruct the embedded 90ms-RKSJ-H font's glyph order on these RIMS files.

This is specific to the older PDFs with a Unicode-sorted CP932 subset.
The separate Adobe-Japan1 fonts do not use this order.
"""


def build():
    symbols = set()
    for p in range(128, 256):
        for s in range(256):
            try:
                word = bytes([p, s]).decode('cp932')
            except UnicodeDecodeError:
                continue
            if len(word) == 1 and (0x2010 <= ord(word) < 0xe000 or ord(word) >= 0xf900):
                symbols.add(word)
    chars = sorted(symbols)
    zero = 607 - chars.index('一')
    return {zero + i: c for i, c in enumerate(chars)}


table = build()


def decode(span):
    """Accept one span from page.get_text('dict'), keeping non-targets unchanged."""
    if span['font'].startswith(('Ryumin-Light-90ms-RK', 'GothicBBB-Medium-90ms-RK')):
        return span['text'].translate(table)
    return span['text']


def validation_text(path, embedded):
    """Collect Japanese-font spans in document order, dropping ASCII spaces."""
    import fitz
    parts = []
    with fitz.open(path) as doc:
        for page in doc:
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    for span in line["spans"]:
                        if not span["font"].startswith(("GothicBBB-", "Ryumin-")):
                            continue
                        if ("-90ms-RK" in span["font"]) != embedded:
                            raise ValueError("unexpected Japanese font family")
                        parts.append(decode(span) if embedded else span["text"])
    return "".join(parts).replace(" ", "")


def validate(reference, embedded):
    expected = validation_text(reference, False)
    actual = validation_text(embedded, True)
    if not expected or expected != actual:
        raise ValueError("Japanese spans disagree")
    return {"matching_chars": len(actual), "distinct_chars": len(set(actual))}


if __name__ == "__main__":
    import argparse
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("reference", help="original Japanese PDF with correct text")
    cli.add_argument("embedded", help="font-embedded PDF of the same document")
    args = cli.parse_args()
    print(validate(args.reference, args.embedded))
