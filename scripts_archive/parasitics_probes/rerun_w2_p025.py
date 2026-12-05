"""Re-run the 2 mm trace over the plane at 0.25 mm spacing with tighter GMRES settings, to see
whether the outlying check-2 result came from the iterative solver."""
import math
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fasthenry as FH   # noqa: E402

w_ = 2 * math.pi * 3e8
out = ROOT / "sim" / "parasitics" / "checks" / "check2_solver"
for opts in (("-c", "1000"), ("-c", "1000", "-t", "1e-4")):
    res = []
    for l in (10.0, 20.0):
        g = K.trace_over_plane(l, 2.0, 0.25, 21.0)
        tag = "_".join(o.replace("-", "") for o in opts).replace(".", "p")
        r = FH.solve(g, out, f"w2_p0_25_l{l:g}_{tag}", 3e8, rule=FH.policy(3e8, 3), options=opts)
        z = r["Z"][0, 0, 0]
        res.append(z)
        print(" ".join(opts), f"l {l:g}: L {z.imag / w_ * 1e9:.5f} nH, R {z.real * 1e3:.4f} mOhm "
              f"({r['record']['seconds']:.1f} s)", flush=True)
    zp = (res[1] - res[0]) / 10.0
    print(" ".join(opts), f"per length: L' {zp.imag / w_ * 1e9:.5f}, L'_ext {(zp.imag - zp.real) / w_ * 1e9:.5f} nH/mm",
          flush=True)
