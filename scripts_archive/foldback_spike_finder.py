"""Diagnosis of the corrupted fault runs (before each case got its own ngspice process): time grid, single-point
spikes and samples above 3 A in a stored run's output transistor current.

Usage: python foldback_spike_finder.py <stored run .txt> [sense resistance in ohm]
"""
import sys
import numpy as np

path = sys.argv[1]
rsense = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
d = np.loadtxt(path, skiprows=1)
t = d[:, 0]
i = (d[:, 1] - d[:, 2]) / rsense
dt = np.diff(t)
print(f"{path}: {len(t)} rows, t from {t[0]:.3e} to {t[-1]:.3e}")
print(f"  non-increasing time steps: {np.sum(dt <= 0)}; min dt {dt.min():.3e}; max dt {dt.max():.3e}")
bad = np.nonzero(dt <= 0)[0]
for k in bad[:10]:
    print(f"    time goes back at row {k}: t[k]={t[k]:.9e}, t[k+1]={t[k+1]:.9e}")
# spikes: points that differ from both neighbours by more than 0.5 A in the same direction
di_prev = i[1:-1] - i[:-2]
di_next = i[1:-1] - i[2:]
spk = np.nonzero((np.abs(di_prev) > 0.5) & (np.abs(di_next) > 0.5) & (np.sign(di_prev) == np.sign(di_next)))[0] + 1
print(f"  single-point spikes over 0.5 A: {len(spk)}")
for k in spk[:15]:
    lo, hi = max(k - 2, 0), min(k + 3, len(t))
    print(f"    row {k}: t={t[k]:.9e}  i={i[k]:.3f} A  neighbours " + ", ".join(f"{i[j]:.3f}" for j in range(lo, hi)),
          "| dt around:", ", ".join(f"{t[j + 1] - t[j]:.2e}" for j in range(lo, hi - 1)))
    print("       columns at the spike:", " ".join(f"{x:.6g}" for x in d[k, 1:]),
          "| row before:", " ".join(f"{x:.6g}" for x in d[k - 1, 1:]))
print(f"  |i| > 3 A at {np.sum(np.abs(i) > 3)} rows; first few times:",
      ", ".join(f"{x:.6e}" for x in t[np.abs(i) > 3][:8]))
