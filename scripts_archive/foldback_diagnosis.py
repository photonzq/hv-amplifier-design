"""Diagnosis behind Section 5.13's simulated fold-back limit (run once; results quoted in the note).

1. The falling edge of the +-100 V step into 300 pF with the fold (4.2 % overshoot, against 0.6 % with the sense
   resistors alone).  Re-runs the step check's own stored deck (sim/runs/step/vfa_foldback_A_fold_mje15034/cl300p)
   with the input's DC value at -2.5 V and with the collector currents of QF1, QF2, QL1 and QL2 saved through
   'save all @q.x1.qf1[ic] ...'.  It showed QF1's base-collector junction passing up to 56 mA into bp while bp dips
   0.24 V below outi.  (0 V sources in the collectors instead stopped the run at t = 25 fs with "timestep too small",
   so the currents are read as device quantities.)
2. The stored shorts with a 100 V command behind 47 ohm and 10 ohm (foldback_sim.py): current, QF1's base-emitter
   voltage and outi over time, and the period of the ringing.

Run from the scripts folder after foldback_sim.py:  python foldback_diagnosis.py <folder for the deck and plots>
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path.cwd()))
import models  # noqa: E402
from ngspice_shared import NgSpice  # noqa: E402

scratch = Path(sys.argv[1])
root = Path.cwd().parent
src = root / "sim" / "runs" / "step" / "vfa_foldback_A_fold_mje15034" / "cl300p" / "step.cir"
deck = src.read_text(encoding="utf-8")
assert deck.count("VIN in 0 DC 0 PULSE(-2.5 ") == 1
deck = deck.replace("VIN in 0 DC 0 PULSE(-2.5 ", "VIN in 0 DC -2.5 PULSE(-2.5 ")
vec = ("v(out) v(outi) v(x1.bp) v(x1.bn) v(x1.bf1) v(x1.bf2) v(x1.o1) v(x1.o2) v(x1.m1) v(x1.m2) "
       "@q.x1.qf1[ic] @q.x1.qf2[ic] @q.x1.ql1[ic] @q.x1.ql2[ic]")
deck = re.sub(r"wrdata step\.txt .*", "wrdata diag.txt " + vec, deck)
NL = chr(10)
deck = deck.replace("tran 0.2n 4.2u 0 0.2n",
                    "save all @q.x1.qf1[ic] @q.x1.qf2[ic] @q.x1.ql1[ic] @q.x1.ql2[ic]" + NL + "tran 0.2n 4.2u 0 0.2n")
folder = scratch / "diag_step"
folder.mkdir(parents=True, exist_ok=True)
(folder / "diag.cir").write_text(deck, encoding="utf-8", newline=NL)
models.prepare()
ng = NgSpice()
out = ng.run_deck(folder / "diag.cir")
d = np.loadtxt(folder / "diag.txt", skiprows=1)
t = d[:, 0]
cols = vec.split()
V = {n: d[:, 1 + k] for k, n in enumerate(cols)}
i_qf1, i_qf2 = V["@q.x1.qf1[ic]"], V["@q.x1.qf2[ic]"]
i_ql1, i_ql2 = V["@q.x1.ql1[ic]"], V["@q.x1.ql2[ic]"]
i_npn = (V["v(x1.o1)"] - V["v(x1.m1)"]) / 1.0
i_pnp = (V["v(x1.m2)"] - V["v(x1.o2)"]) / 1.0
vbe_qf2 = V["v(outi)"] - V["v(x1.bf2)"]
vbe_qf1 = V["v(x1.bf1)"] - V["v(outi)"]
for lo, hi, name in ((0.15e-6, 0.6e-6, "rising edge"), (1.95e-6, 2.5e-6, "falling edge")):
    k = (t > lo) & (t < hi)
    print(f"{name}: |I(QF1)| max {np.abs(i_qf1[k]).max() * 1e3:.2f} mA, |I(QF2)| max {np.abs(i_qf2[k]).max() * 1e3:.2f} mA, "
          f"|I(QL1)| max {np.abs(i_ql1[k]).max() * 1e3:.2f} mA, |I(QL2)| max {np.abs(i_ql2[k]).max() * 1e3:.2f} mA; "
          f"VBE(QF1) {vbe_qf1[k].min():.3f}..{vbe_qf1[k].max():.3f} V, VBE(QF2) {vbe_qf2[k].min():.3f}..{vbe_qf2[k].max():.3f} V; "
          f"I(NPN) max {i_npn[k].max():.3f} A, I(PNP) max {i_pnp[k].max():.3f} A; "
          f"V(bp)-V(outi) {np.min(V['v(x1.bp)'][k] - V['v(outi)'][k]):.2f}..{np.max(V['v(x1.bp)'][k] - V['v(outi)'][k]):.2f} V, "
          f"V(outi)-V(bn) {np.min(V['v(outi)'][k] - V['v(x1.bn)'][k]):.2f}..{np.max(V['v(outi)'][k] - V['v(x1.bn)'][k]):.2f} V")
kf = t > 2.0e-6
v_end = V["v(out)"][t > 3.9e-6].mean(); v_top = V["v(out)"][(t > 1.8e-6) & (t < 1.99e-6)].mean()
print(f"falling edge: from {v_top:.2f} V to {v_end:.2f} V, undershoot {(v_end - V['v(out)'][kf].min()) / (v_top - v_end) * 100:.2f} %")
k0 = (t > 1.8e-6) & (t < 1.99e-6)
print(f"before the falling edge: I(QF2) {np.mean(i_qf2[k0]) * 1e3:.3f} mA, VBE(QF2) {np.mean(vbe_qf2[k0]):.3f} V, "
      f"I(QF1) {np.mean(i_qf1[k0]) * 1e3:.3f} mA, VBE(QF1) {np.mean(vbe_qf1[k0]):.3f} V")
fig, ax = plt.subplots(4, 1, figsize=(7, 9), sharex=True)
k = (t > 1.9e-6) & (t < 2.6e-6)
ax[0].plot(t[k] * 1e6, V["v(out)"][k], label="v(out)")
ax[0].plot(t[k] * 1e6, V["v(outi)"][k], label="v(outi)")
ax[0].legend()
ax[1].plot(t[k] * 1e6, i_qf2[k] * 1e3, label="I(QF2) mA")
ax[1].plot(t[k] * 1e6, i_ql2[k] * 1e3, label="I(QL2) mA")
ax[1].plot(t[k] * 1e6, i_qf1[k] * 1e3, label="I(QF1) mA")
ax[1].legend()
ax[2].plot(t[k] * 1e6, vbe_qf2[k], label="VBE(QF2)")
ax[2].plot(t[k] * 1e6, vbe_qf1[k], label="VBE(QF1)")
ax[2].legend()
ax[3].plot(t[k] * 1e6, i_pnp[k], label="I(PNP out)")
ax[3].plot(t[k] * 1e6, i_npn[k], label="I(NPN out)")
ax[3].legend()
fig.savefig(scratch / "diag_step_fall.png", dpi=110)

# 2. the stored short runs
fig, ax = plt.subplots(3, 1, figsize=(7, 8), sharex=True)
for case, rsense in (("A_fold", 2.5), ("A10_fold", 2.5)):
    f = root / "sim" / "runs" / "foldback" / case / "short_100V" / "short.txt"
    s = np.loadtxt(f, skiprows=1)
    ts, i = s[:, 0], (s[:, 1] - s[:, 3]) / rsense
    vbe = s[:, 5] - s[:, 3]
    ax[0].plot(ts * 1e6, i, label=case)
    ax[1].plot(ts * 1e6, vbe, label=case)
    ax[2].plot(ts * 1e6, s[:, 3], label=case + " outi")
    last = ts > 200e-6
    print(f"{case} short 100 V: last 100 us I {i[last].min():.3f}..{i[last].max():.3f} A, VBE(QF1) "
          f"{vbe[last].min():.3f}..{vbe[last].max():.3f} V, outi {s[last, 3].min():.2f}..{s[last, 3].max():.2f} V")
    # period of the oscillation from the zero crossings of i - mean
    x = i[last] - i[last].mean()
    zc = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]
    if len(zc) > 2:
        print(f"   oscillation period about {np.mean(np.diff(ts[last][zc])) * 1e6:.2f} us")
ax[0].set_ylabel("I(NPN) A")
ax[1].set_ylabel("VBE(QF1) V")
ax[2].set_ylabel("outi V")
ax[0].legend()
ax[2].set_xlabel("t (us)")
fig.savefig(scratch / "diag_short.png", dpi=110)
print("saved")
