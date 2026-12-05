"""Inspect the saved bridge step waveforms (written by bridge_sim.py): per-module output current,
each module's output voltage before its series resistor, and how close that voltage comes to the
+-65 V rails during a +-100 V differential step into 1 nF.  Reads sim/runs/bridge/<case>/step/cl1000p/step.txt;
runs no simulation.

Usage: python bridge_step_inspect.py [B2 B4]"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CASES = {"B2": dict(n=2, rs=22.0), "B4": dict(n=4, rs=47.0)}


def main():
    for case in sys.argv[1:] or ["B2", "B4"]:
        n, rs = CASES[case]["n"], CASES[case]["rs"]
        d = np.loadtxt(ROOT / "sim" / "runs" / "bridge" / case / "step" / "cl1000p" / "step.txt", skiprows=1)
        # one time column, then v(outa), v(outb), v(outi a1..an, b1..bn)
        t = d[:, 0]
        va, vb = d[:, 1], d[:, 2]
        voi = [d[:, 3 + k] for k in range(2 * n)]              # a1..an, b1..bn
        vd = va - vb
        msk = (t >= 0.2e-6) & (t <= 1.0e-6)                     # rising edge
        tt = t[msk] * 1e9
        ia1 = (voi[0][msk] - va[msk]) / rs                      # module a1 current
        dvdt = np.gradient(vd[msk], t[msk]) / 1e6               # V/us
        k_max = int(np.argmax(dvdt))
        v0, v1 = -100.0, 100.0
        k10 = int(np.nonzero(vd[msk] >= v0 + 0.1 * (v1 - v0))[0][0])
        k90 = int(np.nonzero(vd[msk] >= v0 + 0.9 * (v1 - v0))[0][0])
        print(f"##### {case}: {n} modules per side, RS {rs:g} ohm")
        print(f"max slope {dvdt[k_max]:.0f} V/us at t = {tt[k_max]:.1f} ns, load voltage {vd[msk][k_max]:.1f} V, "
              f"module a1 current {ia1[k_max]:.3f} A")
        print(f"10 % at {tt[k10]:.1f} ns, 90 % at {tt[k90]:.1f} ns; module a1 peak current {ia1.max():.3f} A")
        print(f"module a1 output before RS: max {voi[0][msk].max():.1f} V (rail +65 V); "
              f"module b1 output before RS: min {voi[n][msk].min():.1f} V (rail -65 V)")
        print("   t (ns)   v_load (V)  slope (V/us)  i_a1 (A)  v_outi_a1 (V)  v_side_a (V)")
        for tq in (200, 205, 210, 215, 220, 230, 240, 250, 260, 280, 300, 320, 340, 360, 380, 400, 450):
            j = int(np.argmin(np.abs(tt - tq)))
            print(f"   {tt[j]:6.1f}   {vd[msk][j]:9.1f}   {dvdt[j]:10.0f}   {ia1[j]:7.3f}   {voi[0][msk][j]:11.1f}"
                  f"   {va[msk][j]:10.1f}")


if __name__ == "__main__":
    main()
