"""List the high-impedance node's copper (nets bp, bn, b13, b14) of the two-layer reference layout:
each trace segment's end points, length, width and microstrip capacitance over the pour, and each
pad, so that the node's 9 pF can be attributed to its runs.

Usage: python node_trace_lengths.py <project folder>
"""
import math
import sys
from pathlib import Path

root = Path(sys.argv[1])
sys.path.insert(0, str(root / "scripts"))
sys.path.insert(0, str(root))

import numpy as np  # noqa: E402

import inductance_breakdown as IB  # noqa: E402
from parasitics import formulas as F  # noqa: E402

g = IB.L.build(heat_sink_face=False, tab_planes=False)
bd = IB.L.BOARD
for net in ("bp", "bn", "b13", "b14"):
    tot_len = tot_c = 0.0
    print(f"net {net}")
    for s in g.segments:
        if s.net != net:
            continue
        p1, p2 = np.array(g.nodes[s.n1].p), np.array(g.nodes[s.n2].p)
        ln = float(np.linalg.norm(p2 - p1))
        if s.kind == "trace":
            c = F.microstrip(s.w, bd.t_cu, 1.53, 4.2)["C"] * ln
            tot_len += ln
            tot_c += c
            print(f"   trace {s.n1:>14s} -> {s.n2:<14s} ({p1[0]:6.1f},{p1[1]:6.1f}) -> ({p2[0]:6.1f},{p2[1]:6.1f})"
                  f"  L = {ln:5.1f} mm  w = {s.w:4.2f} mm  C = {c:5.2f} pF")
        else:
            print(f"   {s.kind:5s} {s.n1:>14s} -> {s.n2:<14s} L = {ln:5.2f} mm")
    print(f"   traces: {tot_len:.1f} mm, {tot_c:.2f} pF; pF per mm at the widths used: "
          f"{tot_c / tot_len if tot_len else math.nan:.3f}")
for w in (0.3, 0.5, 1.0, 1.5):
    print(f"microstrip over the pour at 1.53 mm, w = {w} mm: {F.microstrip(w, bd.t_cu, 1.53, 4.2)['C'] * 1000:.1f} pF/m")
