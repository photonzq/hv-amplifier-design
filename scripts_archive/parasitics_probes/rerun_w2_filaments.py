"""The 2 mm trace at 0.25 mm plane spacing: does the outlier come from the wide middle filament?
(a) the check's rule (7 filaments across, ratio 6, middle one 1.43 mm wide) with multipole order 3;
(b) 15 filaments across with ratio 2 (middle one 0.67 mm wide), default multipole order."""
import math
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fasthenry as FH   # noqa: E402

w_ = 2 * math.pi * 3e8
out = ROOT / "sim" / "parasitics" / "checks" / "check2_solver"
base = FH.policy(3e8, 3)


def fine(s):
    f = base(s)
    if s.kind == "trace":
        return FH.Filaments(15, 2.0, f.nh, f.rh)
    return f


for tag, rule, opts in (("o3", base, ("-o", "3")), ("n15", fine, ())):
    res = []
    for l in (10.0, 20.0):
        g = K.trace_over_plane(l, 2.0, 0.25, 21.0)
        r = FH.solve(g, out, f"w2_p0_25_l{l:g}_{tag}", 3e8, rule=rule, options=opts)
        z = r["Z"][0, 0, 0]
        res.append(z)
        print(tag, f"l {l:g}: L {z.imag / w_ * 1e9:.5f} nH, R {z.real * 1e3:.4f} mOhm ({r['record']['seconds']:.1f} s)",
              flush=True)
    zp = (res[1] - res[0]) / 10.0
    print(tag, f"per length: L' {zp.imag / w_ * 1e9:.5f}, L'_ext {(zp.imag - zp.real) / w_ * 1e9:.5f} nH/mm", flush=True)
