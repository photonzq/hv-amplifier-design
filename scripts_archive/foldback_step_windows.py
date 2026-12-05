"""Diagnosis of the full-scale steps into 1 uF of foldback_sim.py: the NPN output transistor's current, V_CE, its
ratio to the MJE15034's DC line and the load voltage over windows after the step, for design A and the fold behind
47 ohm and 10 ohm, and the time at which QF1's base-emitter voltage first exceeds 0.65 V.

Run from the scripts folder after foldback_sim.py:  python foldback_step_windows.py <folder for the plot>
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path.cwd()))
import short_circuit_numbers as SC  # noqa: E402

scratch = Path(sys.argv[1])
root = Path.cwd().parent / "sim" / "runs" / "foldback"
cases = (("A", 1.0, False), ("A_fold", 1.0, True), ("A10", 1.0, False), ("A10_fold", 1.0, True))
fig, ax = plt.subplots(4, 1, figsize=(8, 11), sharex=True)
for key, rs_o, fold in cases:
    d = np.loadtxt(root / key / "bigstep_1uF" / "step.txt", skiprows=1)
    t = d[:, 0] - 10e-6
    i = (d[:, 1] - d[:, 2]) / rs_o
    vce = 120.0 - d[:, 1]
    vl = d[:, 4]
    dc = np.array([SC.loglog(max(v, 13.0), SC.MJE_DC) for v in vce])
    ratio = i / dc
    k = t > 0
    ax[0].plot(t[k] * 1e6, i[k], label=key, lw=0.8)
    ax[1].plot(t[k] * 1e6, vce[k], label=key, lw=0.8)
    ax[2].plot(t[k] * 1e6, ratio[k], label=key, lw=0.8)
    ax[3].plot(t[k] * 1e6, vl[k], label=key, lw=0.8)
    for lo, hi in ((0, 2e-6), (2e-6, 10e-6), (10e-6, 40e-6), (40e-6, 100e-6), (100e-6, 300e-6), (300e-6, 600e-6),
                   (600e-6, 1.2e-3)):
        w = (t >= lo) & (t < hi)
        if w.any():
            print(f"{key:9s} {lo * 1e6:6.0f}-{hi * 1e6:6.0f} us: I {i[w].min():.3f}..{i[w].max():.3f} A (mean {i[w].mean():.3f}), "
                  f"VCE {vce[w].min():.0f}..{vce[w].max():.0f} V, ratio to DC line max {ratio[w].max():.2f}, mean P "
                  f"{np.mean(i[w] * vce[w]):.1f} W, load {vl[w].min():.1f}..{vl[w].max():.1f} V")
    if fold:
        vbe = d[:, 5] - d[:, 3]
        print(f"{key:9s} VBE(QF1) before the step {vbe[t < 0][-1]:.3f} V; first time above 0.65 V: "
              f"{t[np.nonzero((vbe > 0.65) & (t > 0))[0][0]] * 1e6:.2f} us")
for a, lab in zip(ax, ("I(NPN) (A)", "VCE (V)", "I / DC line", "load (V)")):
    a.set_ylabel(lab)
    a.set_xscale("log")
ax[0].legend()
ax[3].set_xlabel("time after the step (us)")
ax[2].set_yscale("log")
fig.savefig(scratch / "diag_bigstep.png", dpi=100)
print("saved")
