"""Hypothesis: the failure comes from the trace's lower edges lying exactly on the dielectric
interface (a conductor corner on the interface).  The 1 mm trace (0.1 mm thick) over the plate on
FR-4: (i) sunk 10 um into the board, so that the interface crosses its flat side faces rather than
its edges; (ii) lifted 10 um above the board on an air gap.  Collocation, fixed refinements, each
run limited to 120 s."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC   # noqa: E402
from parasitics.geometry import Geometry             # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
H, t = 1.53, 0.1


def run(stem, opts):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=120)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
        fails = r["text"].count("not converging")
        print(f"{stem:12s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"GMRES failures {fails}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:12s} {' '.join(opts)}: not finished within 120 s", flush=True)
        return False


xs, ys = K.plane_extent(10.0, 0.25, 21.0)
for tag, z0 in (("sunk10", -0.01), ("gap10", 0.01)):
    g = Geometry("microstrip on FR-4, " + tag)
    g.solid("trace", (0.0, 10.0), (-0.5, 0.5), (z0, z0 + t), "conductor", "sig")
    g.solid("plate", xs, ys, (-H - t, -H), "conductor", "gnd")
    g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
    FC.write_input(g, out, tag)
    for m in ("-m4", "-m2", "-m1"):
        if not run(tag, (m, "-t0.0001")):
            break
