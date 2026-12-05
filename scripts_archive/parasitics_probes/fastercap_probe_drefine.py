"""Hypothesis: FasterCap's divided differences across a dielectric panel reach a distance tied to
the input panel's size, so a large interface panel 1.53 mm above the ground plate is evaluated inside
the plate.  Test: the microstrip on FR-4 (copper 0.5 mm and 0.1 mm) with only the dielectric panels
cut into squares no larger than 0.5 mm and 0.25 mm, collocation, fixed refinements; each run 120 s."""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC, panels as P   # noqa: E402
from parasitics.geometry import Geometry                         # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
H = 1.53


def subdivide(p, max_side):
    """Cut a rectangular panel into a grid of pieces no longer than max_side on either side."""
    c = p.corners
    e1, e2 = c[1] - c[0], c[3] - c[0]
    n1 = max(1, math.ceil(np.linalg.norm(e1) / max_side))
    n2 = max(1, math.ceil(np.linalg.norm(e2) / max_side))
    outp = []
    for i in range(n1):
        for j in range(n2):
            o = c[0] + e1 * i / n1 + e2 * j / n2
            q = np.array([o, o + e1 / n1, o + e1 / n1 + e2 / n2, o + e2 / n2])
            outp.append(P.Panel(q, p.normal, p.net, p.eps_out, p.eps_in, p.owner))
    return outp


def run(stem, opts):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=120)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
        fails = r["text"].count("not converging")
        print(f"{stem:16s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"GMRES failures {fails}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:16s} {' '.join(opts)}: not finished within 120 s", flush=True)
        return False


xs, ys = K.plane_extent(10.0, 0.25, 21.0)
for t in (0.5, 0.1):
    g = Geometry("microstrip on FR-4")
    g.solid("trace", (0.0, 10.0), (-0.5, 0.5), (0.0, t), "conductor", "sig")
    g.solid("plate", xs, ys, (-H - t, -H), "conductor", "gnd")
    g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
    cond, _ = P.conductor_panels(g)
    diel = P.dielectric_panels(g)
    for ms in (0.5, 0.25):
        dd = [q for p in diel for q in subdivide(p, ms)]
        stem = f"fr4_t{int(t * 1e3)}_d{int(ms * 1e3)}"
        FC.write_panels(cond, dd, out, stem)
        print(f"{stem}: {len(cond)} conductor and {len(dd)} dielectric input panels", flush=True)
        for m in ("-m4", "-m2", "-m1"):
            if not run(stem, (m, "-t0.0001")):
                break
