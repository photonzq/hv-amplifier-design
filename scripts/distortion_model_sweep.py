"""Section 5.10's two third-harmonic terms evaluated at every point of design A's distortion
sweeps (Section 5.12), against the simulated third harmonic; no simulation is run.

For an output amplitude V at frequency f the node swings about V (bp and bn sit 1.33 V either
side of the output), so

  capacitance term   +|A3|/(3 A1) of Eq. (48), from the node capacitance of Eq. (47) at V; the
                     sign marks a flattening of the voltage's peaks
  VAS term           k3/3, where k3 = i3/i1 is the third harmonic of the VAS's node current
                     (Eq. 50) for the drive whose fundamental equals the node's charging current,
                     i1 = 2 pi f V A1 (A1 the node capacitance's fundamental coefficient); k3 is
                     negative for a compression, which sharpens the peaks

and the closed-loop third harmonic is |capacitance term + VAS term| / |1 + T(3f)|, with T the
simulated loop gain of design A without load (the run behind Table 5).  The amplitude V is the
sweep's simulated amplitude at that point.  Reads ../sim/results/distortion_sweeps.json.

Usage: python distortion_model_sweep.py
"""
import json
import math
import sys

import numpy as np

import distortion_mechanism as M
import hvamp_sim as H

TH = M.THETA[::20]
LOOP = "vfa_v2_ilim"        # design A as in Table 5, loop gain without load


def terms(f, v_amp):
    v = v_amp * np.sin(M.THETA)
    c = M.node_c(v, "all")
    a1, a3 = M.fourier(c * np.cos(M.THETA), 1), M.fourier(c * np.cos(M.THETA), 3)
    cap = abs(a3) / (3 * a1)
    i1_target = 2 * math.pi * f * v_amp * a1
    lo, hi = 0.0, 9.36e-3 * 1.9
    for _ in range(40):                 # drive amplitude whose node-current fundamental is i1_target
        a = 0.5 * (lo + hi)
        ys = M.vas_node_current(a * np.cos(TH), 100, 33, 9.36e-3)
        i1 = 2 * np.mean(ys * np.cos(TH))
        lo, hi = (a, hi) if i1 < i1_target else (lo, a)
    ys = M.vas_node_current(a * np.cos(TH), 100, 33, 9.36e-3)
    k3 = 2 * np.mean(ys * np.cos(3 * TH)) / (2 * np.mean(ys * np.cos(TH)))
    t3 = M.loop_at(LOOP, 3 * f, "cl0p")
    return cap, k3 / 3, abs(1 + t3), i1_target


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    res = json.loads((H.RESULTS / "distortion_sweeps.json").read_text(encoding="utf-8"))["A"]
    pts = [(float(k.replace("MHz", "")) * 1e6, r["0pF"]) for k, r in res["freq"].items()]
    pts += [(2e6, r["0pF"]) for k, r in res["amp"].items()]
    print("    f       V     node i1   cap term   VAS term   |1+T(3f)|   cap alone     both      simulated H3")
    for f, r in sorted(pts, key=lambda p: (p[0], p[1]["amp_V"])):
        cap, vas, l3, i1 = terms(f, r["amp_V"])
        alone, both = cap / l3, abs(cap + vas) / l3
        print(f"  {f/1e6:4.1f} MHz {r['amp_V']:5.1f} V  {i1*1e3:6.2f} mA  {cap*100:+7.3f} %  {vas*100:+7.3f} %  {l3:7.2f}   "
              f"{20*math.log10(alone):6.1f} dBc  {20*math.log10(max(both, 1e-9)):6.1f} dBc  {r['h3_dBc']:6.1f} dBc")


if __name__ == "__main__":
    main()
