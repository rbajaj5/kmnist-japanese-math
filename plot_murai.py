"""Draw two twelve-cell masks using the normalized values from murai.json."""
from murai import read_plate, interior, recover

rows = read_plate()
data = {(r, k): x for r, row in enumerate(rows) for k, x in enumerate(row)}
cells = interior(7)
print("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 465" width="940" height="465">
<title>Murai's triangle with twelve entries hidden in two different ways</title>
<desc>Filled circles show hidden values after recovery. Alternating rows take one round.
A chain of six consecutive hidden parents forces six rounds.</desc>
<rect width="940" height="465" fill="#faf9f4"/>
<path d="M470 30V400" stroke="#d6d5cc"/>
<g font-family="DejaVu Sans, sans-serif" text-anchor="middle" fill="#192c39">
<text x="470" y="441" font-size="16">Filled circles mark the 12 erased entries. Numbers show the recovered values.</text>""")
for cx, mask, color in [(235, {p for p in cells if p[0] % 2}, "#086960"),
                        (705, {p for p in cells if p[1] <= 2} | {(7, 3)}, "#99432a")]:
    visible = {p: x for p, x in data.items() if p not in mask}
    restored, time = recover(visible, mask)
    if len(mask) != 12 or restored != data:
        raise ValueError("wrong reconstruction")
    heading = "One round" if time == 1 else "Six rounds"
    print(f'<text x="{cx}" y="40" font-size="24" font-weight="bold" fill="{color}">{heading}</text>')
    for (r, k), value in sorted(restored.items()):
        x, y = cx + 25 * (2*k-r), 80 + 43*r
        fill, ink, stroke = (color, "white", color) if (r, k) in mask else ("#ffffff", "#192c39", "#a4afb3")
        print(f'<g transform="translate({x} {y})"><circle r="19" fill="{fill}" stroke="{stroke}"/>'
              f'<text y="6" fill="{ink}" font-size="17">{value}</text></g>')
print("</g></svg>")
