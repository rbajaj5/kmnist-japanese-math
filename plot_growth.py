"""Plot the primary corpus only, with cumulative token count on the x axis."""
from pathlib import Path
import csv

rows = list(csv.DictReader(Path(__file__).with_name("growth.csv").read_text().splitlines()))[:463]
end = int(rows[-1]["tokens"])


def x(t):
    return 62+round(856*t/end, 2)


def y(k):
    return 398-10*k


s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 476" width="980" height="476" role="img">',
     '<title>Two attachment orders reach a minimum of 28</title>',
     '<desc>In the original notes both reach eight. Each reaches 26 by 68,477 tokens, '
     'then reaches 28 at different points in the blog posts.</desc>',
     '<rect width="980" height="476" fill="#fcfbf7"/>',
     '<g font-family="system-ui,sans-serif" font-size="15" fill="#203145">']
put = s.append


def label(u, v, text, opts=""):
    put(f'<text x="{u}" y="{v}" {opts}>{text}</text>')


label(30, 35, "Minimum lexical valency across 71 Japanese sources",
      'font-size="23" font-weight="700"')
for k in range(0, 29, 4):
    put(f'<path d="M60 {y(k)}H918" stroke="#d1d6d9"/>')
    label(46, y(k)+5, k, 'text-anchor="end"')
for t in (0, 20000, 40000, 60000, 80000, 100000, 120000, end):
    label(x(t), 425, f"{t:,}", 'text-anchor="middle"')
label(490, 455, "Cumulative retained tokens in corpus order", 'text-anchor="middle"')
for t, caption in [(68477, "30 added PDFs"), (83546, "Blog posts begin")]:
    put(f'<path d="M{x(t)} 100V398" stroke="#747f8b" stroke-dasharray="2 4"/>')
    label(x(t)-6 if t == 68477 else x(t)+6, 97, caption,
          'text-anchor="end"' if t == 68477 else "")
for side, color, name, a in [("LR", "#135998", "Left first", 33),
                              ("RL", "#c54610", "Right first", 195)]:
    dash = ' stroke-dasharray="7 5"' if side == "RL" else ""
    style = f'stroke="{color}" stroke-width="3.4" fill="none"{dash}'
    put(f'<path d="M{a} 65h40" {style}/>')
    label(a+50, 70, name)
    points = [(x(int(r["tokens"])), y(int(r[side]))) for r in rows]
    path = "M%s %s" % points[0] + "".join(f"H{u}V{v}" for u, v in points[1:])
    put(f'<path d="{path}" {style}/>')
for t, k, text in [(3506, 8, "Original 18 pages"), (end, 28, "28")]:
    put(f'<circle cx="{x(t)}" cy="{y(k)}" r="5" fill="#fcfbf7" stroke="#203145" stroke-width="2.5"/>')
    label(x(t)+12, y(k)+(26 if k == 8 else 6), text, 'font-weight="700"')
put('</g></svg>')
print("\n".join(s))
