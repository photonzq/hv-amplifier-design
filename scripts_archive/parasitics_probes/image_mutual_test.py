"""Check 3's image control: the mutual inductance of two trace-and-image loops, with FastHenry's
default iterative solver and multipole products, with tighter tolerances, and with the direct LU
solver (no plane, so the problem is small)."""
import math
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import fasthenry as FH          # noqa: E402
from parasitics.geometry import SIGMA_CU, Geometry, square_for_tube   # noqa: E402

H, T, W = 1.53, 0.035, 0.8
w_ = 2 * math.pi * 3e8
out = ROOT / "sim" / "parasitics" / "checks" / "check3_solver"
rule = FH.policy(3e8, 3)


def build(s, l):
    g = Geometry("image control")
    zt, zi = T / 2, -2 * H - T / 2
    sv, sig = square_for_tube(0.65, 0.025, SIGMA_CU, length=H + T)
    for k, y in ((1, -s / 2), (2, s / 2)):
        g.node(f"a{k}", (0.0, y, zt))
        g.node(f"b{k}", (l, y, zt))
        g.seg(f"t{k}", f"a{k}", f"b{k}", W, T, f"s{k}", kind="trace")
        g.node(f"ai{k}", (0.0, y, zi))
        g.node(f"bi{k}", (l, y, zi))
        g.seg(f"i{k}", f"ai{k}", f"bi{k}", W, T, f"r{k}", kind="trace")
        g.seg(f"end{k}", f"b{k}", f"bi{k}", sv, sv, f"s{k}", sigma=sig, kind="via")
        g.port(f"a{k}", f"ai{k}", f"line{k}")
    return g


for s in (5.0, 10.0):
    expect = 0.1 * math.log(1 + (2 * (H + T / 2) / s) ** 2)
    for tag, opts in (("default", ()), ("tight", ("-t", "1e-6", "-b", "1e-6")), ("lu", ("-sludecomp",))):
        Z = []
        for l in (10.0, 20.0):
            r = FH.solve(build(s, l), out, f"img_s{s:g}_l{l:g}_{tag}", 3e8, rule=rule, options=opts)
            Z.append(r["Z"][0])
        dz = (Z[1] - Z[0]) / 10.0
        m = dz[0, 1].imag / w_ * 1e9 / 2
        m21 = dz[1, 0].imag / w_ * 1e9 / 2
        lself = dz[0, 0].imag / w_ * 1e9 / 2
        print(f"s {s:g} {tag:8s}: M' = {m:.5f} (Z21: {m21:.5f}) nH/mm, L' = {lself:.5f} nH/mm, "
              f"filament image formula {expect:.5f}", flush=True)
