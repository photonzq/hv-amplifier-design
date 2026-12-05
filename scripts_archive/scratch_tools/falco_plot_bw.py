"""Read -3 dB bandwidth versus capacitive load from the vector plot in a
Falco WMA-300A datasheet (page 2, 'Frequency response for different
capacitive loads'). Usage: python -I falco_plot_bw.py <pdf> <page_index>"""
import sys
import math

# With python -I the user site-packages are not on the path; if PyMuPDF lives there, add that folder:
# sys.path.append(r"<folder that holds pymupdf>")
import pymupdf  # noqa: E402

pdf, pidx = sys.argv[1], int(sys.argv[2])
page = pymupdf.open(pdf)[pidx]
drs = page.get_drawings()

# Grid lines (light blue dotted) and black axis lines/ticks of the LEFT plot (x < 330 pt)
hl, vl = [], []
for dr in drs:
    for it in dr["items"]:
        if it[0] != "l":
            continue
        p1, p2 = it[1], it[2]
        if max(p1.x, p2.x) > 330:
            continue
        if abs(p1.y - p2.y) < 0.01 and abs(p1.x - p2.x) > 50:
            hl.append(round(p1.y, 2))
        if abs(p1.x - p2.x) < 0.01 and abs(p1.y - p2.y) > 50:
            vl.append(round(p1.x, 2))
hl = sorted(set(hl))
vl = sorted(set(vl))
print("long horizontal lines y:", hl)
print("long vertical lines x:", vl)

# Short black ticks on x axis
ticks = []
for dr in drs:
    col = dr.get("color") or (1, 1, 1)
    if all(abs(c) < 0.01 for c in col):
        for it in dr["items"]:
            if it[0] == "l":
                p1, p2 = it[1], it[2]
                if abs(p1.x - p2.x) < 0.01 and 0.5 < abs(p1.y - p2.y) < 8 and p1.x < 330:
                    ticks.append((round(p1.x, 2), round(min(p1.y, p2.y), 2)))
print("short vertical black ticks:", sorted(set(ticks))[:60])

curves = []
for dr in drs:
    col = dr.get("color")
    if col and len(dr["items"]) >= 150:
        pts = []
        for it in dr["items"]:
            if it[0] == "l":
                pts += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
            elif it[0] == "c":
                pts += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
        curves.append((tuple(round(c, 2) for c in col), pts))
for col, pts in curves:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    print(col, "x range", round(min(xs), 2), round(max(xs), 2), "y range", round(min(ys), 2), round(max(ys), 2))

# Calibration from grid: x ticks at decades 10^0..10^8; y grid 40..10 at 101.21..221.34
x0, x8 = 78.75, 278.24
def x2f(x):
    return 10 ** (8 * (x - x0) / (x8 - x0))
ya, yb = 101.21, 221.34  # gain 40, 10
def y2g(y):
    return 40 + (y - ya) * (10 - 40) / (yb - ya)

labels = {(1.0, 0.0, 0.0): "0 pF", (1.0, 0.5, 0.25): "100 pF", (0.6, 0.6, 0.0): "1 nF",
          (0.0, 0.8, 0.0): "10 nF", (0.0, 0.6, 0.0): "100 nF", (0.0, 0.0, 0.8): "1 uF",
          (0.56, 0.23, 0.9): "10 uF"}
print()
for col, pts in curves:
    pts = sorted(set(pts))
    g = [(x2f(x), y2g(y)) for x, y in pts]
    g0 = sum(v for f, v in g if f < 3) / max(1, len([1 for f, v in g if f < 3]))
    gpk = max(v for f, v in g)
    fpk = [f for f, v in g if v == gpk][0]
    target = g0 / math.sqrt(2)
    f3 = None
    for (fa, va), (fb, vb) in zip(g, g[1:]):
        if va >= target > vb and fb > fa:
            # log-linear interpolation
            t = (va - target) / (va - vb)
            f3 = 10 ** (math.log10(fa) + t * (math.log10(fb) - math.log10(fa)))
            break
    print(f"{labels.get(col, col):>7}: G0={g0:.2f} V/V, peak {gpk:.2f} at {fpk:.3g} Hz, -3dB at {f3:.3g} Hz")
