"""The capacitance per metre of one top-layer trace against the width W of the ground cut out beneath
it, from sim/results/pour_cutout_2d.json only (run pour_cutout_2d.py first):

fig26_pour_cutout  the two-layer board (1.53 mm of FR-4, pour on the bottom face) and the 7628 four-layer
                   board (L2 cut out, L3 kept), each for traces 0.4 mm and 0.8 mm wide; W = 0 is the
                   ground left in place.  The dashed line is the two-layer trace with no pour at all,
                   inside the 50 mm / 20 mm enclosure.

Style and export as in make_figures.py.

Usage: python make_cutout_figure.py
"""
import json

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import hvamp_sim as H
import make_figures as MF

C = MF.COLORS


def main():
    MF.style()
    d = json.loads((H.RESULTS / "pour_cutout_2d.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    for board, col in (("two_layer", C["primary"]), ("four_layer_7628", C["warm_accent"])):
        for w, ls in (("0.4", "-"), ("0.8", (0, (5, 2)))):
            row = d[board][f"w={w}"]
            pts = sorted((float(k), v) for k, v in row.items() if k not in ("none", "closed_form_far_plane"))
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, lw=1.5, ls=ls, marker="o", ms=3.5)
    ax.axhline(d["two_layer"]["w=0.4"]["none"], color=C["annotation"], lw=1.0, ls=":", zorder=0)
    ax.text(39.5, d["two_layer"]["w=0.4"]["none"] - 3, "two-layer, 0.4 mm, no pour at all", ha="right",
            va="top", color=C["annotation"])
    ax.set_xlim(-1, 41)
    ax.set_ylim(0, 215)
    ax.set_xlabel("Width of the ground cut out beneath the trace, $W$ (mm)")
    ax.set_ylabel("Trace capacitance to ground (pF/m)")
    handles = [Line2D([], [], color=C["primary"], lw=1.5, marker="o", ms=3.5),
               Line2D([], [], color=C["primary"], lw=1.5, ls=(0, (5, 2)), marker="o", ms=3.5),
               Line2D([], [], color=C["warm_accent"], lw=1.5, marker="o", ms=3.5),
               Line2D([], [], color=C["warm_accent"], lw=1.5, ls=(0, (5, 2)), marker="o", ms=3.5)]
    labels = ["two-layer, 0.4 mm trace", "two-layer, 0.8 mm trace", "7628, L2 cut out, 0.4 mm",
              "7628, L2 cut out, 0.8 mm"]
    ax.legend(handles, labels, loc="upper right", handlelength=2.2)
    MF.export(fig, "fig26_pour_cutout")
    print("fig26 done")


if __name__ == "__main__":
    main()
