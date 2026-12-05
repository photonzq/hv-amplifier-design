"""FasterCap and thin conductors, second probe: (1) zero-thickness sheets in air with finer fixed
refinements; (2) the trace over the plate with the FR-4 board between them and the copper 100 um
thick.  Each run limited to 90 s."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC, panels as P   # noqa: E402
from parasitics.geometry import Geometry                         # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
H, l, w, t = 1.53, 10.0, 1.0, 0.1
xs, ys = K.plane_extent(l, 0.25, 21.0)


def run(stem, opts):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=90)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
        print(f"{stem:10s} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, "
              f"asymmetry {asym:.1e}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:10s} {' '.join(opts)}: not finished within 90 s", flush=True)
        return False


for m in ("-m0.3", "-m0.15", "-m0.07"):
    if not run("thick_sheet", (m, "-t0.0001")):
        break
for sub in (False, True):
    g = Geometry("probe")
    g.solid("trace", (0.0, l), (-w / 2, w / 2), (0.0, t), "conductor", "sig")
    g.solid("plate", xs, ys, (-H - t, -H), "conductor", "gnd")
    if sub:
        g.solid("board", xs, ys, (-H, 0.0), "dielectric", "FR4")
    stem = "fr4_t100" if sub else "air_t100"
    FC.write_input(g, out, stem)
    for m in ("-m2", "-m1", "-m0.7"):
        if not run(stem, (m, "-t0.0001")):
            break
