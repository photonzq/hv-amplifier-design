"""The four-layer board against the two-layer board, from sim/results/inductance_breakdown_4layer.json
only (run inductance_breakdown.py four first):

fig23_four_layer  (a) the recommended stack-up, JLCPCB's JLC04161H-7628, in cross-section (thicknesses
                  to scale within the board, the copper drawn six times thicker), with what each
                  layer carries; (b) the critical branches' inductance on the two-layer board and on
                  the four JLCPCB stacks, same placement and routing, NPN half unless marked; (c) the
                  capacitance of the main nets to ground, with the 56 pF bound on outi of Eq. (35)
                  (R_S = 47 ohm).  The hatched bars are the variant with the planes cut out under
                  the node's copper (7628 stack).

Style and export as in make_figures.py.

Usage: python make_four_layer_figure.py
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

import make_figures as MF

C = MF.COLORS
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sim" / "results" / "inductance_breakdown_4layer.json"
BOARDS = [("two-layer", "Two-layer, 1.6 mm", C["grey_accent"]),
          ("JLC04161H-7628", "Four-layer, 7628 prepreg (0.21 mm)", C["primary"]),
          ("JLC04161H-2116", "Four-layer, 2116 prepreg (0.12 mm)", C["teal_accent"]),
          ("JLC04161H-3313", "Four-layer, 3313 prepreg (0.10 mm)", C["purple_accent"]),
          ("JLC04161H-1080", "Four-layer, 1080 prepreg (0.076 mm)", C["warm_accent"])]
VOID_LABEL = "Four-layer, 7628, planes cut out under the node"
BRANCHES = [("NPN driver base", "Driver\nbase"), ("NPN CB to base", "$C_B$ to\ndriver base"),
            ("NPN driver emitter", "Driver emitter\nto output base"),
            ("NPN output emitter", "Output emitter\nto star"), ("PNP output emitter", "Output emitter\nto star, PNP"),
            ("NPN collector", "Output collector\nto decoupling"), ("NPN sense", "$R_O$ between\nlimiter taps")]
NETS = [("bp", "bp"), ("bn", "bn"), ("outi", "outi"), ("d1", "d1"), ("d2", "d2")]
OUTI_BOUND_PF = 56.0          # Eq. (35) with f_T,out = 60.5 MHz and R_S = 47 ohm


def stack_panel(ax):
    layers = [("L1", 0.035, "Cu"), ("7628 prepreg, 0.21 mm, $\\varepsilon_r$ = 4.4", 0.2104, "pp"),
              ("L2", 0.0152, "Cu"), ("core, 1.065 mm, $\\varepsilon_r$ = 4.6", 1.065, "core"),
              ("L3", 0.0152, "Cu"), ("7628 prepreg, 0.21 mm", 0.2104, "pp"), ("L4", 0.035, "Cu")]
    roles = {"L1": "parts, signal traces, the node bp and bn, decoupling at every collector",
             "L2": "ground plane over the whole board",
             "L3": "ground plane, joined to L2 by a ground via beside every signal via",
             "L4": "rails under the heat sink, rows C0–C2, O and D, ground pour"}
    x0, x1 = 0.55, 2.5
    y = 0.0
    for name, t, kind in layers:
        h = t * (6.0 if kind == "Cu" else 1.0)
        col = {"Cu": "#C47A2C", "pp": "#E6DDB8", "core": "#D9CF9F"}[kind]
        ax.add_patch(Rectangle((x0, y - h), x1 - x0, h, facecolor=col, edgecolor=C["text"], linewidth=0.5))
        if kind == "Cu":
            ax.text(x0 - 0.06, y - h / 2, name, ha="right", va="center")
            ax.text(x1 + 0.1, y - h / 2, roles[name], ha="left", va="center")
        else:
            ax.text((x0 + x1) / 2, y - h / 2, name, ha="center", va="center")
        y -= h
    ax.set_xlim(0.0, 6.4)
    ax.set_ylim(y - 0.03, 0.03)
    ax.axis("off")
    ax.text(0.0, 1.0, "(a)", transform=ax.transAxes, ha="left", va="top")


def bars(ax, groups, getter, ylabel, void=None):
    nb = len(BOARDS)
    width = 0.8 / (nb + (1 if void else 0))
    x = np.arange(len(groups))
    for k, (key, label, col) in enumerate(BOARDS):
        ax.bar(x - 0.4 + width * (k + 0.5), [getter(key, g) for g, _ in groups], width=width, color=col, label=label)
    if void:
        vals = [void(g) for g, _ in groups]
        mask = np.array([v is not None for v in vals])
        ax.bar((x - 0.4 + width * (nb + 0.5))[mask], [v for v in vals if v is not None], width=width,
               facecolor="white", edgecolor=C["primary"], hatch="////", linewidth=0.8, label=VOID_LABEL)
    ax.set_xticks(x)
    ax.set_xticklabels([lab for _, lab in groups])
    ax.set_xlim(-0.5, len(groups) - 0.5)
    ax.set_ylabel(ylabel)
    ax.tick_params(axis="x", which="both", top=False, bottom=False)


def main():
    MF.style()
    d = json.loads(DATA.read_text(encoding="utf-8"))
    fig = plt.figure(figsize=(6.5, 6.6), constrained_layout=True)
    gs = fig.add_gridspec(3, 1, height_ratios=[1.0, 1.6, 1.35])
    a, b, c = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    stack_panel(a)
    v7 = d["JLC04161H-7628"]
    bars(b, BRANCHES, lambda key, br: d[key]["branches"][br], "Inductance (nH)",
         void=lambda br: v7["branches_void"][br] if br in ("NPN driver base", "NPN CB to base") else None)
    b.set_ylim(0, 46)
    handles, labels = b.get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=2, handlelength=1.4, columnspacing=2.0,
               frameon=False)
    b.text(0.01, 0.97, "(b)", transform=b.transAxes, ha="left", va="top")
    bars(c, NETS, lambda key, net: d[key]["capacitance"][net]["total"], "Capacitance to ground (pF)",
         void=lambda net: v7["capacitance_void"][net]["total"] if net in ("bp", "bn") else None)
    xo = [n for n, _ in NETS].index("outi")
    c.plot([xo - 0.45, xo + 0.45], [OUTI_BOUND_PF] * 2, color=C["text"], linewidth=1.0, linestyle=(0, (5, 2)))
    c.text(xo + 0.48, OUTI_BOUND_PF, "56 pF, Eq. (35)", ha="left", va="center")
    c.set_ylim(0, 62)
    c.text(0.01, 0.97, "(c)", transform=c.transAxes, ha="left", va="top")
    MF.export(fig, "fig23_four_layer")
    print("fig23 done")


if __name__ == "__main__":
    main()
