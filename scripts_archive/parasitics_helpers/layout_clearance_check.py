"""Clearance check of the reference layout's copper: every pair of copper features of different nets
on the same layer (top or bottom), as axis-aligned rectangles, with their smallest gap.
Traces: their segments widened to the trace width (square ends extended by half the width).
Pads: the pad solids (top) and, for the through-hole leads of the parts on the heat sink, the same
pad on the bottom.  Vias: a square pad of side drill + 0.5 mm on both layers.  The pour: the bottom
rectangle from POUR_Y0, net gnd.  Usage: python layout_clearance_check.py <project folder> [min gap]"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import layout_two_layer as L   # noqa: E402

GAP = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
g = L.build(heat_sink_face=False)
b = L.BOARD
rects = []   # (layer, net, x0, x1, y0, y1, what)
for s in g.segments:
    p1, p2 = g.nodes[s.n1].p, g.nodes[s.n2].p
    if s.kind == "trace":
        layer = "top" if abs(p1[2] - b.z_top) < 1e-6 and abs(p2[2] - b.z_top) < 1e-6 else (
            "bot" if abs(p1[2] - b.z_bot) < 1e-6 and abs(p2[2] - b.z_bot) < 1e-6 else None)
        if layer is None:
            continue
        hw = s.w / 2
        x0, x1 = sorted((p1[0], p2[0]))
        y0, y1 = sorted((p1[1], p2[1]))
        rects.append((layer, s.net, x0 - hw, x1 + hw, y0 - hw, y1 + hw, s.name))
    elif s.kind == "via":
        drill = s.w  # square stand-in side; use the via's name to choose the pad
        pad = 1.0 if "_hole" in s.name else 0.8      # TO-92 lead holes: their own 1.0 mm pads
        if s.name.startswith("Vsma"):
            pad = 1.5
        x, y = p1[0], p1[1]
        for layer in ("top", "bot"):
            rects.append((layer, s.net, x - pad / 2, x + pad / 2, y - pad / 2, y + pad / 2, s.name))
for so in g.solids:
    if so.label == "pad":
        rects.append(("top", so.what, so.x[0], so.x[1], so.y[0], so.y[1], so.name))
        if any(so.name.startswith(r) for r in ("Q13_", "Q14_", "Q15_", "Q16_", "RS_", "QB_", "QC_")):
            rects.append(("bot", so.what, so.x[0], so.x[1], so.y[0], so.y[1], so.name + "(bottom)"))
rects.append(("bot", "gnd", 0.5, 99.5, L.POUR_Y0, 59.5, "pour"))


def gap(a, c):
    dx = max(c[2] - a[3], a[2] - c[3], 0.0)
    dy = max(c[4] - a[5], a[4] - c[5], 0.0)
    if dx == 0.0 and dy == 0.0:
        return -min(a[3] - c[2], c[3] - a[2], a[5] - c[4], c[5] - a[4])   # overlap depth, negative
    return (dx * dx + dy * dy) ** 0.5


bad = []
for i in range(len(rects)):
    for j in range(i + 1, len(rects)):
        a, c = rects[i], rects[j]
        if a[0] != c[0] or a[1] == c[1]:
            continue
        d = gap(a, c)
        if d < GAP:
            bad.append((d, a[0], a[6], a[1], c[6], c[1]))
bad.sort()
print(f"{len(rects)} copper rectangles; pairs of different nets closer than {GAP} mm: {len(bad)}")
for d, layer, n1, net1, n2, net2 in bad:
    print(f"  {layer}: {n1} ({net1}) / {n2} ({net2}): {d:+.3f} mm")
