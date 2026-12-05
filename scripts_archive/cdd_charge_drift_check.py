"""Static check behind the speed-up capacitor CDD (no simulation is run).

1. From the onsemi cards, the charge that the output transistors' collector-base
   capacitance takes and gives back over one period of a full-swing sine, and the average
   current that this charge transfer forces through the link RD || CDD between the drivers'
   emitters.
2. From the saved 2 MHz full-power runs (10 periods, 5 us), the two output transistors'
   currents at every voltage peak and each period's dissipation, to see whether the runs
   had settled.

Usage: python cdd_charge_drift_check.py <project folder>
"""
import math
import re
import sys
from pathlib import Path

import numpy as np


def card(lib_text: str, name: str) -> dict:
    """CJC, VJC, MJC, XCJC, BF of one .MODEL card."""
    m = re.search(r"\.MODEL\s+" + re.escape(name) + r"\s+\w+(.*?)(?=\n\.MODEL|\Z)", lib_text, re.S | re.I)
    body = m.group(1).replace("\n+", " ")
    out = {}
    for key in ("CJC", "VJC", "MJC", "XCJC", "BF"):
        mm = re.search(r"\b" + key + r"\s*=\s*([-+0-9.eE]+)", body)
        out[key] = float(mm.group(1)) if mm else None
    return out


def c_of_v(c, v):
    return c["CJC"] / (1.0 + v / c["VJC"]) ** c["MJC"]


def q_between(c, v1, v2):
    """Charge to move the junction's reverse voltage from v1 to v2 (closed form)."""
    k = c["CJC"] * c["VJC"] / (1.0 - c["MJC"])
    f = lambda v: (1.0 + v / c["VJC"]) ** (1.0 - c["MJC"])
    return k * (f(v2) - f(v1))


def main(root: Path) -> None:
    lib = (root / "sim" / "models" / "_lib" / "onsemi_bjt.lib").read_text(encoding="utf-8", errors="replace")
    n, p = card(lib, "MJE15034_M"), card(lib, "MJE15035_M")
    print("cards:", "MJE15034", n, "\n       MJE15035", p)
    for v in (30.0, 119.0):
        print(f"C_cb at {v:g} V: MJE15034 {c_of_v(n, v)*1e12:.1f} pF, MJE15035 {c_of_v(p, v)*1e12:.1f} pF")
    # reverse voltage of each output transistor's collector-base junction over the swing:
    # rails +-120 V, base about 0.7 V beyond the 99.8 V peak of outi (300 pF case)
    v_lo, v_hi = 120.0 - 100.5, 120.0 + 99.1
    q_n, q_p = q_between(n, v_lo, v_hi), q_between(p, v_lo, v_hi)
    print(f"V_CB from {v_lo:.1f} V to {v_hi:.1f} V: Q15 = {q_n*1e9:.2f} nC, Q16 = {q_p*1e9:.2f} nC, "
          f"sum {(q_n+q_p)*1e9:.2f} nC")
    for f in (1e6, 2e6):
        print(f"  average link current at {f/1e6:g} MHz: {(q_n+q_p)*f*1e3:.1f} mA")
    for rd in (150.0, 68.0):
        print(f"  RD = {rd:g} ohm carries {1.22/rd*1e3:.1f} mA at 1.22 V")

    runs = root / "sim" / "runs" / "sine"
    cases = [("vfa_rs47_cdd100n_mje15034", "RD 150, CDD 100 nF"),
             ("vfa_rs47_cdd1u_mje15034", "RD 150, CDD 1 uF"),
             ("vfa_rs47_cdd1u_rd68.0_mje15034", "RD 68, CDD 1 uF (earlier front end)"),
             ("vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.72k_ilim1.0_mje15034", "design A as in the note"),
             ("vfa_mos_fdp_fqp3p50_fdp5n50nz", "design A, MOSFET pair, RO 1 ohm"),
             ("vfa_mos_fdp_ro0.82_fqp3p50_fdp5n50nz", "design A, MOSFET pair, RO 0.82 ohm")]
    f0, vp, vn = 2e6, 120.0, -120.0
    for folder, label in cases:
        for cl in ("cl0p_2MHz", "cl300p_2MHz"):
            fn = runs / folder / cl / "sine.txt"
            if not fn.exists():
                continue
            deck = (runs / folder / cl / "sine.cir").read_text(encoding="utf-8", errors="replace")
            ro = float(re.search(r"^RO1\s+\S+\s+\S+\s+([0-9.eE+-]+)", deck, re.M).group(1))
            d = np.loadtxt(fn, skiprows=1, ndmin=2)
            t = d[:, 0]
            tu = np.linspace(0.0, t[-1], 20001)
            voi, vo1, vo2 = (np.interp(tu, t, d[:, k]) for k in (2, 3, 4))
            ie1, ie2 = (vo1 - voi) / ro, (voi - vo2) / ro
            print(f"\n{label}, {cl}:")
            print("  period  P15 [W]  P16 [W]   at +peak: I15, I16 [mA]   at -peak: I15, I16 [mA]")
            per = 1.0 / f0
            for k in range(int(round(t[-1] / per))):
                sel = (tu >= k * per) & (tu < (k + 1) * per)
                p15 = np.mean((vp - vo1[sel]) * ie1[sel])
                p16 = np.mean((vo2[sel] - vn) * ie2[sel])
                ip = np.flatnonzero(sel)[np.argmax(voi[sel])]
                im = np.flatnonzero(sel)[np.argmin(voi[sel])]
                print(f"  {k:6d} {p15:8.1f} {p16:8.1f}      {ie1[ip]*1e3:7.1f} {ie2[ip]*1e3:7.1f}"
                      f"             {ie1[im]*1e3:7.1f} {ie2[im]*1e3:7.1f}")
            # distortion of v(out) over three windows of four periods, as check_sine does it
            # for the last one (4096 points, harmonics at bins 4k)
            vo = d[:, 1]
            for k0 in (2, 4, 6):
                tw = np.linspace(k0 * per, (k0 + 4) * per, 4096, endpoint=False)
                spec = np.abs(np.fft.rfft(np.interp(tw, t, vo))) * 2 / 4096
                a1 = spec[4]
                h = [spec[4 * m] / a1 for m in range(2, 11)]
                thd = math.sqrt(sum(x * x for x in h))
                print(f"  periods {k0}-{k0+3}: H2 {20*math.log10(h[0]):6.1f} dBc, H3 {20*math.log10(h[1]):6.1f} dBc, "
                      f"THD {thd*100:.3f} %")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
