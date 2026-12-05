"""Check 3, s = 10 mm: the plane's mutual inductance (difference of 10 and 20 mm lines) with the
plate reaching 3 mm and 15 mm beyond the lines' ends and 10 mm and 20 mm beside them, at 0.5 mm
spacing and multipole order 3, against the exact image control (0.00749 nH/mm by LU)."""
import math
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fasthenry as FH          # noqa: E402
from parasitics.geometry import SIGMA_CU, Geometry, Plane, square_for_tube   # noqa: E402

H, T, W = 1.53, 0.035, 0.8
w_ = 2 * math.pi * 3e8
out = ROOT / "sim" / "parasitics" / "checks" / "check3_solver"
rule = FH.policy(3e8, 3)
s, p = 10.0, 0.5


def build(l, margin, side):
    g = Geometry("two traces over a plate")
    zt, zp = T / 2, -H - T / 2
    sv, sig = square_for_tube(0.65, 0.025, SIGMA_CU, length=H + T)
    contacts = {}
    for k, y in ((1, -s / 2), (2, s / 2)):
        g.node(f"a{k}", (0.0, y, zt))
        g.node(f"b{k}", (l, y, zt))
        g.seg(f"t{k}", f"a{k}", f"b{k}", W, T, f"s{k}", kind="trace")
        g.node(f"r{k}", (0.0, y, zp))
        g.node(f"v{k}", (l, y, zp))
        g.seg(f"via{k}", f"b{k}", f"v{k}", sv, sv, f"s{k}", sigma=sig, kind="via")
        contacts[f"r{k}"] = (0.0, y)
        contacts[f"v{k}"] = (l, y)
        g.port(f"a{k}", f"r{k}", f"line{k}")
    xs, ys = K.plane_extent(l, p, s + 2 * side, margin)
    g.plane(Plane("gnd", "z", zp, xs, ys, T, p, net="gnd", nhinc=3, rh=2.0, contacts=contacts))
    return g


for margin, side in ((3.0, 10.0), (15.0, 10.0), (15.0, 20.0)):
    M = []
    for l in (10.0, 20.0):
        r = FH.solve(build(l, margin, side), out, f"margin{margin:g}_side{side:g}_l{l:g}", 3e8, rule=rule,
                     options=("-o", "3"))
        Z = r["Z"][0]
        M.append(0.5 * (Z[0, 1] + Z[1, 0]))
        print(f"margin {margin:g}, side {side:g}, l {l:g}: M12 {Z[0, 1].imag / w_ * 1e9:.5f}, "
              f"M21 {Z[1, 0].imag / w_ * 1e9:.5f} nH ({r['record']['seconds']:.1f} s)", flush=True)
    print(f"  per length: M' = {(M[1] - M[0]).imag / w_ * 1e9 / 10:.5f} nH/mm", flush=True)
