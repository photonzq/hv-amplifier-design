"""Largest ratio of an NPN output transistor's collector current to the MJE15034's DC safe-operating
current over the last cycle of a saved full-swing sine (no simulation; reads the waveform files
written by parallel_sim.py and bridge_sim.py).  The DC line is bridge_sim.soa_dc, read off the data
sheet's Fig. 2.  The collector current is taken as the current in the transistor's 1 ohm emitter
resistor.

Usage: python soa_ratio_saved.py"""
from pathlib import Path

import numpy as np

from bridge_sim import soa_dc

RUNS = Path(__file__).resolve().parent.parent / "sim" / "runs"
CASES = [  # label, file, positive rail, output-transistor emitter node, module output node, frequency
    ("single-ended, four modules, 2 MHz", RUNS / "parallel" / "A1x4" / "sine" / "cl1000p_2MHz" / "sine.txt",
     120.0, "x1.o1", "outi1", 2e6),
    ("single-ended, four modules, 1 MHz", RUNS / "parallel" / "A1x4" / "sine" / "cl1000p_1MHz" / "sine.txt",
     120.0, "x1.o1", "outi1", 1e6),
    ("bridge B2, 2 MHz", RUNS / "bridge" / "B2" / "sine" / "cl1000p_2MHz" / "sine.txt", 65.0, "xa1.o1", "outia1", 2e6),
    ("bridge B2, 1 MHz", RUNS / "bridge" / "B2" / "sine" / "cl1000p_1MHz" / "sine.txt", 65.0, "xa1.o1", "outia1", 1e6),
    ("bridge B4, 2 MHz", RUNS / "bridge" / "B4" / "sine" / "cl1000p_2MHz" / "sine.txt", 65.0, "xa1.o1", "outia1", 2e6),
    ("bridge B4, 1 MHz", RUNS / "bridge" / "B4" / "sine" / "cl1000p_1MHz" / "sine.txt", 65.0, "xa1.o1", "outia1", 1e6),
]


def main():
    for label, path, vrail, o1, outi, f0 in CASES:
        names = open(path, encoding="utf-8").readline().split()
        d = np.loadtxt(path, skiprows=1)
        col = {nm: d[:, k] for k, nm in enumerate(names)}
        t = col["time"]
        m = t > t[-1] - 1.0 / f0
        vce = vrail - col[f"v({o1})"][m]
        ic = col[f"v({o1})"][m] - col[f"v({outi})"][m]
        ok = ic > 1e-3
        ratio = ic[ok] / np.array([soa_dc(v) for v in vce[ok]])
        k = int(np.argmax(ratio))
        p = vce * ic
        j = int(np.argmax(p))
        print(f"{label}: largest I_C / I_DC = {ratio[k]:.3f} at {vce[ok][k]:.1f} V and {ic[ok][k]:.3f} A "
              f"(DC limit {soa_dc(vce[ok][k]):.4f} A); worst power {p[j]:.1f} W at {vce[j]:.1f} V and {ic[j]:.3f} A")


if __name__ == "__main__":
    main()
