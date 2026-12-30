"""Render the observed domain only. Uses the standard library."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def render(rows):
    x = lambda n: 68 + (n-1)*48
    y = lambda k: 388 - (k-1)*39
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="462" '
           'viewBox="0 0 960 462" role="img" aria-labelledby="title desc">',
           '<title id="title">Minimum lexical valency by page count</title>',
           '<desc id="desc">Left-first reaches eight at page count eight. '
           'Right-first reaches eight at fifteen. The recoded left-first '
           'grammar assigns one category per output letter throughout.</desc>',
           '<rect width="960" height="462" fill="#fbfbf7"/>',
           '<g font-family="system-ui,sans-serif" font-size="15" fill="#253342">']

    def label(a, b, msg, attrs=""):
        svg.append(f'<text x="{a}" y="{b}" {attrs}>{msg}</text>')

    def line(a, b, c, d, color, width=1):
        svg.append(f'<path d="M{a} {b}L{c} {d}" stroke="{color}" stroke-width="{width}"/>')

    label(40, 38, "Minimum lexical valency by page count", 'font-size="23" font-weight="700"')
    for k in range(1, 9):
        line(64, y(k), 898, y(k), "#d6dcdb")
        label(38, y(k)+5, str(k), 'text-anchor="middle"')
    for row in rows:
        n = row["n"]
        label(x(n), 416, str(n), 'text-anchor="middle"')
    label(476, 446, "Pages included, starting at printed page 2", 'text-anchor="middle"')
    for key, color, name, pos in [("LR", "#125694", "Left first", 48),
                                   ("RL", "#c34513", "Right first", 242),
                                   ("rigid_LR", "#0c7564", "Rigid recoding of left first · new alphabet", 441)]:
        line(pos, 74, pos+32, 74, color, 3)
        label(pos+42, 79, name)
        points = [(x(r["n"]), y(r[key]["rigid_k" if key == "rigid_LR" else "minimum"])) for r in rows]
        path = "M%d %d" % points[0] + "".join(f"H{a}V{b}" for a, b in points[1:])
        dash = ' stroke-dasharray="7 5"' if key == "RL" else ""
        svg.append(f'<path d="{path}" stroke="{color}" stroke-width="3" fill="none"{dash}/>')
        for a, b in [*points, (pos+16, 74)]:
            if key == "RL":
                svg.append(f'<rect x="{a-3}" y="{b-3}" width="6" height="6" fill="{color}"/>')
            else:
                svg.append(f'<circle cx="{a}" cy="{b}" r="5" fill="#fbfbf7" stroke="{color}" stroke-width="2"/>')
    return "\n".join(svg+["</g></svg>"]) + "\n"


if __name__ == "__main__":
    data = json.loads((ROOT / "k_results.json").read_text(encoding="utf-8"))
    print(render(data["prefixes"]), end="")
