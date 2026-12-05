"""The figure of Section 5.2: the voltage across the drivers' link and the NPN output
transistor's dissipation, period by period, over 1000 periods of a full-power 2 MHz sine
(cdd_long_runs.py): RD = 68 ohm alone, RD = 33 ohm, and RD = 68 ohm with the clamp, each
without load and with 300 pF.  Style and export as in make_figures.py.

Usage: python make_link_figure.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np

import make_figures as MF

RES = MF.ROOT / "sim" / "results" / "cdd_long_runs.json"
CASES = [("rd68", "$R_D$ = 68 Ω", MF.COLORS["warm_accent"]),
         ("rd33", "$R_D$ = 33 Ω", MF.COLORS["cool_accent"]),
         ("clamp5", "$R_D$ = 68 Ω with the clamp", MF.COLORS["primary"])]
LOADS = [("cl300p", "300 pF", "-"), ("cl0p", "no load", MF.DASH)]


def main():
    MF.style()
    res = json.loads(RES.read_text(encoding="utf-8"))
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.2, 4.6), sharex=True, constrained_layout=True)
    for key, label, color in CASES:
        for load, lname, ls in LOADS:
            per = res[f"{key}_{load}"]["periods"]
            t = (np.array([p["k"] for p in per]) + 0.5) * 0.5          # period centres, us
            a1.plot(t, [p["v_link_mean"] for p in per], color=color, linestyle=ls, linewidth=1.5,
                    label=f"{label}, {lname}")
            a2.plot(t, [p["p15"] for p in per], color=color, linestyle=ls, linewidth=1.5)
    a1.set_ylabel("Voltage across the link (V)")
    a2.set_ylabel("NPN output transistor (W)")
    a2.set_xlabel(r"Time (µs)")
    a1.set_xlim(0, 500)
    a1.set_ylim(1.2, 2.2)
    a2.set_ylim(0, 50)
    a1.legend(loc="center right", fontsize=MF.FONT_SIZE, handlelength=2.6)
    for ax, tag in ((a1, "(a)"), (a2, "(b)")):
        ax.text(0.02, 0.95, tag, transform=ax.transAxes, va="top", ha="left")
    MF.export(fig, "fig14_link_long_runs")
    plt.close(fig)
    print("saved fig14_link_long_runs")


if __name__ == "__main__":
    main()
