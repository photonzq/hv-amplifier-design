"""Is it the writer or thin copper?  FasterCap on structures with an FR-4 slab and thick conductors:
(a) two 10 x 10 mm plates, 0.5 mm thick, with a 10 x 10 x 1.53 mm FR-4 slab between them;
(b) the 1 mm trace over the plate on the FR-4 board, both conductors 0.5 mm thick.
Each run limited to 90 s; the log is searched for GMRES failures."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC   # noqa: E402
from parasitics.geometry import Geometry             # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
H = 1.53


def run(stem, opts):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=90)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        a, b = names.index("top" if "top" in names else "sig"), names.index("gnd")
        c2 = FC.two_terminal(Cs, a, b) * 1e12
        fails = r["text"].count("not converging")
        print(f"{stem:14s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"GMRES failures {fails}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:14s} {' '.join(opts)}: not finished within 90 s", flush=True)
        return False


g = Geometry("plates with FR-4")
g.solid("top", (0.0, 10.0), (0.0, 10.0), (0.0, 0.5), "conductor", "top")
g.solid("bot", (0.0, 10.0), (0.0, 10.0), (-H - 0.5, -H), "conductor", "gnd")
g.solid("slab", (0.0, 10.0), (0.0, 10.0), (-H, 0.0), "dielectric", "FR4")
FC.write_input(g, out, "plates_fr4")
print("parallel plate with fringing neglected:", 8.8541878128e-3 * 4.2 * 100 / H, "pF")
for m in ("-m2", "-m1", "-m0.7"):
    if not run("plates_fr4", (m, "-t0.0001")):
        break
xs, ys = K.plane_extent(10.0, 0.25, 21.0)
g = Geometry("thick microstrip on FR-4")
g.solid("trace", (0.0, 10.0), (-0.5, 0.5), (0.0, 0.5), "conductor", "sig")
g.solid("plate", xs, ys, (-H - 0.5, -H), "conductor", "gnd")
g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
FC.write_input(g, out, "fr4_t500")
for m in ("-m2", "-m1", "-m0.7"):
    if not run("fr4_t500", (m, "-t0.0001")):
        break
