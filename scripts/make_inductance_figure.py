"""Breakdown of the reference layout's branch inductances, from sim/results/inductance_breakdown.json
only (run inductance_breakdown.py first; no field solver):

fig22_inductance_breakdown  each critical branch of the NPN half and the PNP half as a stacked bar of
                            its contributions (the rows of its partial-inductance matrix, grouped:
                            inside the package, lead from the body to the board, through-hole or via,
                            trace without the pour, trace over the pour, parts), with the total at the
                            bar's end.  Contributions that the mutual terms make negative are drawn to
                            the left of zero.

Style and export as in make_figures.py.

Usage: python make_inductance_figure.py
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

import make_figures as MF

C = MF.COLORS
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sim" / "results" / "inductance_breakdown.json"
BRANCHES = [("driver base", "Driver base, from the VAS tap"), ("CB to base", "$C_B$ to the driver's base"),
            ("driver emitter", "Driver's emitter to the output base"),
            ("output emitter", "Output emitter to the outi star"),
            ("collector", "Output collector to its decoupling"), ("driver collector", "Driver collector to its decoupling"),
            ("sense", "$R_O$ between the limiter's taps")]
CATS = [("inside the package", "Inside the package", C["warm_accent"]),
        ("lead, body to board", "Lead, body to board", C["brown_accent"]),
        ("through-hole or via", "Through-hole or via", C["neutral"]),
        ("trace without the pour", "Trace without the pour", C["primary"]),
        ("trace over the pour", "Trace over the pour", C["teal_accent"]),
        ("part", "Parts (stopper, $R_O$, capacitor)", C["cool_accent"])]


def grouped(r):
    out = {k: 0.0 for k, _, _ in CATS}
    for k, v in r["groups"].items():
        out["part" if k.startswith("part ") else k] += v
    return out


def main():
    MF.style()
    d = json.loads(DATA.read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(6.5, 4.6), constrained_layout=True)
    ylab, ypos = [], []
    y = 0.0
    for key, label in BRANCHES:
        for half in ("NPN", "PNP"):
            r = d[half][key]
            g = grouped(r)
            left_pos, left_neg = 0.0, 0.0
            for cat, _, col in CATS:
                v = g[cat]
                if v >= 0:
                    ax.barh(y, v, left=left_pos, height=0.7, color=col, edgecolor="white", linewidth=0.4)
                    left_pos += v
                else:
                    ax.barh(y, v, left=left_neg, height=0.7, color=col, edgecolor="white", linewidth=0.4)
                    left_neg += v
            ax.text(left_pos + 0.6, y, f"{r['total']:.1f}", va="center", ha="left")
            ylab.append(f"{label}, {half}" if half == "NPN" else "PNP")
            ypos.append(y)
            y -= 0.85
        y -= 0.55
    ax.set_yticks(ypos)
    ax.set_yticklabels(ylab)
    ax.tick_params(axis="y", which="both", left=False, right=False)
    ax.axvline(0.0, color=C["axes"], linewidth=0.8)
    ax.set_xlim(-1.0, 50.0)
    ax.set_ylim(min(ypos) - 0.7, max(ypos) + 0.7)
    ax.set_xlabel("Inductance (nH)")
    handles = [Patch(facecolor=col, label=name) for _, name, col in CATS]
    ax.legend(handles=handles, loc="lower right", frameon=False)
    MF.export(fig, "fig22_inductance_breakdown")
    print("fig22 done")


if __name__ == "__main__":
    main()
