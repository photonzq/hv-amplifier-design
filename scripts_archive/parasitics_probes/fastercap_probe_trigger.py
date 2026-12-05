"""(A) The parallel plates that converged, but with the top plate 5 x 5 mm on the 10 x 10 mm slab, so
that dielectric panels on the slab's top face the bottom plate.  (B) The microstrip on FR-4 (copper
0.1 mm) with every interface written the other way round (outperm 4.2, inperm 1, reference points
inside the FR-4), which describes the same model.  Collocation; each run limited to 120 s."""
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


def run(stem, opts, a, b="gnd"):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=120)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index(a), names.index(b)) * 1e12
        fails = r["text"].count("not converging")
        print(f"{stem:14s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"GMRES failures {fails}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:14s} {' '.join(opts)}: not finished within 120 s", flush=True)
        return False


g = Geometry("small top plate")
g.solid("top", (2.5, 7.5), (2.5, 7.5), (0.0, 0.5), "conductor", "top")
g.solid("bot", (0.0, 10.0), (0.0, 10.0), (-H - 0.5, -H), "conductor", "gnd")
g.solid("slab", (0.0, 10.0), (0.0, 10.0), (-H, 0.0), "dielectric", "FR4")
FC.write_input(g, out, "smalltop")
for m in ("-m4", "-m2"):
    if not run("smalltop", (m, "-t0.0001"), "top"):
        break

xs, ys = K.plane_extent(10.0, 0.25, 21.0)
g = Geometry("microstrip, interfaces reversed")
g.solid("trace", (0.0, 10.0), (-0.5, 0.5), (0.0, 0.1), "conductor", "sig")
g.solid("plate", xs, ys, (-H - 0.1, -H), "conductor", "gnd")
g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
cond, _ = P.conductor_panels(g)
diel = P.dielectric_panels(g)
rev = []
for p in diel:
    n = FC._normal_vector(p)
    rev.append(P.Panel(p.corners, tuple(-n), None, p.eps_in, p.eps_out, p.owner))
FC.write_panels(cond, rev, out, "reversed")
print("reversed list file:", (out / "reversed.lst").read_text().splitlines()[-1])
for m in ("-m4", "-m2"):
    if not run("reversed", (m, "-t0.0001"), "sig"):
        break
