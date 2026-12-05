"""The ringing at the onset of a fault in the stored fold-back runs (foldback_sim.py), as quoted in Section 5.13's part
on the limiter's own ringing (run once; no simulation).

For each run: the time after which the current's swing about its 50 ns running mean stays below 20 mA, within the
first 10 us after the fault, the first extrema of the current and the period of the ringing.  Covers design A, the fold
with RZ = 10 ohm, with the collector diodes, design A with 220 pF across each limiter's base resistor, and the full
network, behind 47 ohm and 10 ohm, in shorts with 50 V and 100 V commands and in the step into 1 uF.

Run from the scripts folder after foldback_sim.py:  python foldback_onset_ringing.py
"""
from pathlib import Path

import numpy as np

root = Path.cwd().parent / "sim" / "runs" / "foldback"
CASES = ("A", "A10", "A_foldz10", "A10_foldz10", "A_foldzd", "A10_foldzd", "A_cl", "A10_cl", "A_foldzdl", "A10_foldzdl")
RUNS = [(c, r, t0) for c in CASES for r, t0 in (("short_50V", 1e-6), ("short_100V", 1e-6), ("bigstep_1uF", 10e-6))]
for key, run, t0 in RUNS:
    f = root / key / run / ("step.txt" if "bigstep" in run else "short.txt")
    if not f.exists():
        continue
    d = np.loadtxt(f, skiprows=1)
    t, i = d[:, 0] - t0, d[:, 1] - d[:, 2]
    w = (t > 0) & (t < 10e-6)
    tu = np.arange(0, 10e-6, 1e-9)                      # uniform 1 ns resampling
    iu = np.interp(tu, t[w], i[w])
    k = 50
    dev = iu - np.convolve(iu, np.ones(k) / k, mode="same")
    big = np.nonzero(np.abs(dev[k:-k]) > 0.02)[0]
    settle = tu[k:-k][big[-1]] if big.size else 0.0
    ext = [j for j in range(1, len(iu) - 1) if (iu[j] - iu[j - 1]) * (iu[j + 1] - iu[j]) < 0 and abs(dev[j]) > 0.01]
    peaks = [(tu[j], iu[j]) for j in ext][:8]
    per = np.diff([p[0] for p in peaks[::2]]) if len(peaks) > 4 else []
    print(f"{key:12s} {run:12s}: swing above 20 mA until {settle * 1e6:.2f} us; first extrema "
          + ", ".join(f"{a * 1e9:.0f} ns {b:.3f} A" for a, b in peaks)
          + (f"; period {np.mean(per) * 1e9:.1f} ns" if len(per) else ""))
