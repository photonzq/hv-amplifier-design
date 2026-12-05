"""FasterCap and thin conductors: check 6's 1 mm trace over the plate in air, 10 mm long, with the
copper 35 um, 100 um and 300 um thick, and as zero-thickness sheets (one layer of panels at the
copper's middle).  A series of fixed refinements per case; each run limited to 60 s."""
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC, panels as P   # noqa: E402
from parasitics.geometry import Geometry                         # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
H, l, w = 1.53, 10.0, 1.0
xs, ys = K.plane_extent(l, 0.25, 21.0)


def sheet(x, y, z, net):
    c = np.array([[x[0], y[0], z], [x[1], y[0], z], [x[1], y[1], z], [x[0], y[1], z]], float)
    return P.Panel(c, ("z", 1), net, 1.0)


cases = {}
for t in (0.035, 0.1, 0.3):
    g = Geometry("probe")
    g.solid("trace", (0.0, l), (-w / 2, w / 2), (0.0, t), "conductor", "sig")
    g.solid("plate", xs, ys, (-H - t, -H), "conductor", "gnd")
    cp, _ = P.conductor_panels(g)
    cases[f"t{t * 1e3:g}um"] = (cp, [])
# sheets: the trace at the middle of the 35 um copper, the plate likewise; split the trace sheet
# along its length into two panels (aspect ratio 5) as panels.limit_aspect would
tr = [sheet((0.0, 5.0), (-w / 2, w / 2), 0.0175, "sig"), sheet((5.0, 10.0), (-w / 2, w / 2), 0.0175, "sig")]
cases["sheet"] = (tr + [sheet(xs, ys, -H - 0.0175, "gnd")], [])
for name, (cond, diel) in cases.items():
    FC.write_panels(cond, diel, out, f"thick_{name}")
    for m in ("-m2", "-m1", "-m0.7"):
        opts = (m, "-t0.0001")
        try:
            r = FC.run(out / f"thick_{name}.lst", options=opts, timeout=60)
            names, C = FC.read_matrix(r["text"])
            Cs, asym = FC.symmetric(C)
            c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
            print(f"{name:8s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, "
                  f"asymmetry {asym:.1e}, {r['seconds']:.1f} s", flush=True)
        except subprocess.TimeoutExpired:
            print(f"{name:8s} {' '.join(opts)}: not finished within 60 s", flush=True)
