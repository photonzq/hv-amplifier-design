"""Figure 21 of Section 5.10: the simulated loop gain of design A and of the two op-amp front
ends C1 and C2, without load (solid) and with 10 nF behind the 47 ohm series resistor (dashed),
from the saved Middlebrook runs (pole_budget.py for design A, opamp_front_end.py for C1 and C2).
The dots mark each crossover (first sweep point below 0 dB), and the horizontal line a 50 deg
phase margin.  Reference lines are drawn thinner than the 1.5 pt data curves.

Usage: python make_opamp_figure.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from make_figures import COLORS, DASH, ROOT, export, style

RUNS = ROOT / "sim" / "runs" / "loop"


def curves():
    a = json.loads((ROOT / "sim" / "results" / "pole_budget.json").read_text(encoding="utf-8"))["curves"]
    out = {}
    for load, key in (("0", "A_0pF"), ("10n", "A_10000pF")):
        c = a[key]
        out[("A", load)] = (np.array(c["f"]), np.array(c["mag_t"]), np.array(c["ph_t"]))
    for d, tag in (("C1", "opc1"), ("C2", "opc2")):
        for load, sub in (("0", "cl0p"), ("10n", "cl10000p")):
            x = np.loadtxt(RUNS / f"{tag}_mje15034" / sub / "loop_gain.txt", skiprows=1)
            out[(d, load)] = (x[:, 0], x[:, 1], x[:, 2])
    return out


def main():
    style()
    data = curves()
    colors = {"A": COLORS["primary"], "C1": COLORS["warm_accent"], "C2": COLORS["cool_accent"]}
    fig, (am, ap) = plt.subplots(2, 1, figsize=(4.2, 4.9), sharex=True, constrained_layout=True)
    for (d, load), (f, mag, ph) in data.items():
        m = f >= 1e4
        f, mag, ph = f[m], mag[m], ph[m]
        ls = "-" if load == "0" else DASH
        am.semilogx(f, 20 * np.log10(mag), color=colors[d], linewidth=1.5, linestyle=ls)
        ap.semilogx(f, ph, color=colors[d], linewidth=1.5, linestyle=ls)
        k = int(np.nonzero(mag < 1)[0][0])
        ap.plot(f[k], ph[k], marker="o", markersize=4, color=colors[d], linestyle="none")
    am.axhline(0, color=COLORS["annotation"], linewidth=0.8)
    ap.axhline(-130, color=COLORS["annotation"], linewidth=0.8)
    ap.text(1.3e4, -126, "50° margin", ha="left", va="bottom", color=COLORS["annotation"])
    handles = [Line2D([], [], color=colors[d], linewidth=1.5, label=lab)
               for d, lab in (("A", "design A"), ("C1", "design C1"), ("C2", "design C2"))]
    handles += [Line2D([], [], color=COLORS["neutral"], linewidth=1.5, label="no load"),
                Line2D([], [], color=COLORS["neutral"], linewidth=1.5, linestyle=DASH, label="10 nF")]
    am.legend(handles=handles, loc="lower left")
    am.set_ylabel("Loop gain $|T|$ (dB)")
    ap.set_ylabel("Phase of $T$ (degrees)")
    ap.set_xlabel("Frequency (Hz)")
    am.set_xlim(1e4, 3e8)
    am.set_ylim(-45, 60)
    ap.set_ylim(-200, -60)
    ap.set_yticks([-180, -135, -90])
    export(fig, "fig8_opamp_front_ends_loop")
    print("figure written")


if __name__ == "__main__":
    main()
