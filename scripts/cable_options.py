"""The cable between the amplifier and a capacitive load: what its characteristic impedance and the
series resistor R_S do to the response at the load and to the current the amplifier must supply.
No circuit simulation: the amplifier is an ideal voltage source (its closed-loop output impedance,
small below the crossover, is neglected) behind R_S, the cable a lossless transmission line, the
load a capacitor.

With the line's chain matrix [[cos t, j Z0 sin t], [j sin t / Z0, cos t]], t = omega l / v, and the
load Z_L = 1 / (j omega C_L), the load voltage per volt of amplifier output is

    H = 1 / (cos t + j (Z0 / Z_L) sin t + R_S (j sin t / Z0 + cos t / Z_L)),

and the current into the line is I = H (j sin t / Z0 + cos t / Z_L) per volt.  With R_S = Z0 (source
termination) this reduces to H = exp(-j t) / (1 + j omega Z0 C_L): the load sees a first-order
low-pass of Z0 C_L whatever the length.

Cables, by their manufacturers' nominal impedance and capacitance per metre (v = 1/(Z0 C'),
L' = Z0^2 C'):
  RG-58  50 ohm, 101 pF/m (Belden 8259)
  RG-59  75 ohm, 66.9 pF/m (Belden 8241)
  RG-62  93 ohm, 44.3 pF/m (Belden 9269)
  RG-63  125 ohm, 32.9 pF/m (secondary tables)
  RG-114 185 ohm, 21.3 pF/m (secondary tables)
Lengths 0.5, 1, 2 and 5 m; R_S = 47 ohm (the design) and R_S = Z0; C_L = 300 pF.

For each case: the cable's own capacitance l C', the -3 dB frequency at the load, the largest
peaking, the response at 2 MHz, and the current per 100 V of amplifier output at 2 MHz and at
its largest below 20 MHz.

Results go to ../sim/results/cable_options.json.

Usage: python cable_options.py
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sim" / "results" / "cable_options.json"
CABLES = {"RG-58": (50.0, 101.0), "RG-59": (75.0, 66.9), "RG-62": (93.0, 44.3), "RG-63": (125.0, 32.9),
          "RG-114": (185.0, 21.3)}
LENGTHS = (0.5, 1.0, 2.0, 5.0)
C_L = 300e-12
R_S_DEFAULT = 47.0
F = np.logspace(4, 8, 4001)


def response(z0, cp, length, rs, cl=C_L, f=F):
    w = 2 * np.pi * f
    v = 1 / (z0 * cp * 1e-12)
    t = w * length / v
    zl = 1 / (1j * w * cl)
    h = 1 / (np.cos(t) + 1j * (z0 / zl) * np.sin(t) + rs * (1j * np.sin(t) / z0 + np.cos(t) / zl))
    i = h * (1j * np.sin(t) / z0 + np.cos(t) / zl)
    return h, i


def summarize(h, i, f=F):
    g = np.abs(h)
    k = np.nonzero(g < 1 / math.sqrt(2))[0]
    f3 = float(f[k[0]]) if k.size else float("nan")
    m20 = f <= 20e6
    return dict(f3_MHz=f3 / 1e6, peak_dB=float(20 * np.log10(g[f <= max(f3, 1e5)].max())),
                h_2MHz_dB=float(20 * np.log10(np.interp(2e6, f, g))),
                i_2MHz_A_per_100V=float(100 * np.interp(2e6, f, np.abs(i))),
                i_max_A_per_100V_below_20MHz=float(100 * np.abs(i[m20]).max()),
                f_at_i_max_MHz=float(f[m20][np.argmax(np.abs(i[m20]))] / 1e6))


def main():
    res = {"lumped, no cable": {}}
    for rs in (47.0, 200.0):
        h, i = response(50.0, 101.0, 1e-9, rs)
        res["lumped, no cable"][f"R_S {rs:g}"] = summarize(h, i)
    print(f"{'cable':7s} {'len':>4s} {'C cable':>8s} {'R_S':>5s} {'f3 MHz':>7s} {'peak dB':>8s} {'2 MHz dB':>9s} "
          f"{'I 2MHz':>7s} {'I max<20M':>9s} {'at MHz':>7s}")
    for key, r in res["lumped, no cable"].items():
        print(f"{'none':7s} {'-':>4s} {0:8.0f} {key[4:]:>5s} {r['f3_MHz']:7.2f} {r['peak_dB']:8.2f} {r['h_2MHz_dB']:9.2f} "
              f"{r['i_2MHz_A_per_100V']:7.3f} {r['i_max_A_per_100V_below_20MHz']:9.3f} {r['f_at_i_max_MHz']:7.2f}")
    for name, (z0, cp) in CABLES.items():
        res[name] = {}
        for ln in LENGTHS:
            for rs in sorted({47.0, z0}):
                h, i = response(z0, cp, ln, rs)
                s = summarize(h, i)
                s.update(z0=z0, c_per_m_pF=cp, length_m=ln, rs=rs, c_cable_pF=cp * ln,
                         delay_ns=ln * z0 * cp * 1e-3)
                res[name][f"{ln:g} m, R_S {rs:g}"] = s
                print(f"{name:7s} {ln:4.1f} {cp*ln:8.0f} {rs:5.0f} {s['f3_MHz']:7.2f} {s['peak_dB']:8.2f} "
                      f"{s['h_2MHz_dB']:9.2f} {s['i_2MHz_A_per_100V']:7.3f} {s['i_max_A_per_100V_below_20MHz']:9.3f} "
                      f"{s['f_at_i_max_MHz']:7.2f}")
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print("I: current into the cable per 100 V of amplifier output (A); peak: largest |H| up to f3 (dB)")


if __name__ == "__main__":
    main()
