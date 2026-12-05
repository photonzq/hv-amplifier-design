"""The microstrip on FR-4 with collocation failed even with 0.5 mm conductors.  Same models with the
Galerkin scheme (-g), and the trace on the board without the ground plate.  Each run limited to
120 s."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC   # noqa: E402
from parasitics.geometry import Geometry             # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
H = 1.53


def run(stem, opts, a="sig", b="gnd"):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=120)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        val = (FC.two_terminal(Cs, names.index(a), names.index(b)) if b in names else Cs[names.index(a), names.index(a)])
        fails = r["text"].count("not converging")
        print(f"{stem:14s} {' '.join(opts)}: C = {val * 1e12:.5f} pF, {FC.panel_count(r['text'])} panels, "
              f"asymmetry {asym:.1e}, GMRES failures {fails}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:14s} {' '.join(opts)}: not finished within 120 s", flush=True)
        return False


for m in ("-m4", "-m2"):
    if not run("fr4_t500", (m, "-g", "-t0.0001")):
        break
for m in ("-m4", "-m2"):
    if not run("fr4_t100", (m, "-g", "-t0.0001")):
        break
xs, ys = K.plane_extent(10.0, 0.25, 21.0)
g = Geometry("trace on the board alone")
g.solid("trace", (0.0, 10.0), (-0.5, 0.5), (0.0, 0.1), "conductor", "sig")
g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
FC.write_input(g, out, "board_only")
for opts in (("-m2", "-t0.0001"), ("-m2", "-g", "-t0.0001")):
    run("board_only", opts, b="none")
