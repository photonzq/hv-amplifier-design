"""Hypothesis: FasterCap uses the distance of a dielectric panel's reference point, not only its side.
The microstrip on FR-4 (copper 0.1 mm and 0.035 mm thick) written with every dielectric panel's
reference point 1 um off the panel instead of a quarter of its shortest side.  Collocation, fixed
refinements, each run limited to 120 s."""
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


def write_small_refs(cond, diel, stem, d=1e-3):
    """As fastcap.write_panels, but with each dielectric panel's reference point d (mm) off its centre."""
    rec = FC.write_panels(cond, diel, out, stem)
    lines = []
    for fn in rec["files"]:
        if "_d" not in fn:
            continue
        txt = (out / fn).read_text().splitlines()
        new = [txt[0]]
        for line in txt[1:]:
            p = line.split()
            c = np.array([float(x) for x in p[2:14]]).reshape(4, 3) * 1e3
            n = np.cross(c[1] - c[0], c[2] - c[0])
            n /= np.linalg.norm(n)
            r_old = np.array([float(x) for x in p[14:17]]) * 1e3
            if np.dot(r_old - c.mean(axis=0), n) < 0:
                n = -n
            r = (c.mean(axis=0) + d * n) * 1e-3
            new.append(" ".join(p[:14]) + " " + " ".join(f"{x:.9e}" for x in r))
        (out / fn).write_text("\n".join(new) + "\n")
        lines.append(fn)
    return lines


def run(stem, opts):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=120)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
        fails = r["text"].count("not converging")
        print(f"{stem:14s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"GMRES failures {fails}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:14s} {' '.join(opts)}: not finished within 120 s", flush=True)
        return False


xs, ys = K.plane_extent(10.0, 0.25, 21.0)
for t in (0.1, 0.035):
    g = Geometry("microstrip on FR-4")
    g.solid("trace", (0.0, 10.0), (-0.5, 0.5), (0.0, t), "conductor", "sig")
    g.solid("plate", xs, ys, (-H - t, -H), "conductor", "gnd")
    g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
    cond, _ = P.conductor_panels(g)
    diel = P.dielectric_panels(g)
    stem = f"ref1um_t{int(round(t * 1e3))}"
    write_small_refs(cond, diel, stem)
    for m in ("-m4", "-m2", "-m1", "-m0.7"):
        if not run(stem, (m, "-t0.0001")):
            break
