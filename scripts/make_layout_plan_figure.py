"""Plan view of the reference two-layer layout (parasitics/layout_two_layer.py), from the geometry
only (nothing is solved):

fig21_layout_plan  (a) the top layer: the parts' outlines (the bodies on the heat sink above the
                   board, the chip parts on it), the traces, pads and vias, coloured by net, with
                   the parts' names; (b) the bottom layer: the rail strips, the rows C0, C1, C2, O
                   and D below the row of pins, the outi star, the vias and the ground pour.

Style and export as in make_figures.py.

Usage: python make_layout_plan_figure.py
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import make_figures as MF                                   # noqa: E402
from parasitics import layout_two_layer as L                 # noqa: E402
from parasitics.packages import TO92, TO126, TO220           # noqa: E402

C = MF.COLORS
NET_COLOR = {"outi": C["warm_accent"], "out": C["warm_accent"], "bp": C["primary"], "bn": C["teal_accent"],
             "d1": C["purple_accent"], "d2": C["brown_accent"], "vp": C["cool_accent"], "vn": C["cool_accent"],
             "gnd": C["grey_accent"]}
OTHER = C["neutral"]
XWIN = (8.0, 88.0)


def color(net):
    return NET_COLOR.get(net, OTHER)


def layer_of(g, s):
    b = L.BOARD
    z1, z2 = g.nodes[s.n1].p[2], g.nodes[s.n2].p[2]
    if abs(z1 - b.z_top) < 1e-6 and abs(z2 - b.z_top) < 1e-6:
        return "top"
    if abs(z1 - b.z_bot) < 1e-6 and abs(z2 - b.z_bot) < 1e-6:
        return "bot"
    return None


def via_radius(name):
    """Pad radius: the standard via's 0.8 mm pad, a TO-92 lead's 1.0 mm pad, the SMA's legs."""
    if "_hole" in name:
        return 0.5
    if name.startswith("Vsma"):
        return 0.75
    return 0.4


def draw_copper(ax, g, layer):
    for s in g.segments:
        if s.kind == "trace" and layer_of(g, s) == layer:
            (x1, y1, _), (x2, y2, _) = g.nodes[s.n1].p, g.nodes[s.n2].p
            hw = s.w / 2
            x0, x1_ = sorted((x1, x2))
            y0, y1_ = sorted((y1, y2))
            ax.add_patch(Rectangle((x0 - hw, y0 - hw), x1_ - x0 + 2 * hw, y1_ - y0 + 2 * hw, facecolor=color(s.net),
                                   edgecolor="none", alpha=0.85, zorder=3))
        elif s.kind == "via":
            x, y, _ = g.nodes[s.n1].p
            ax.add_patch(Circle((x, y), via_radius(s.name), facecolor="white", edgecolor=color(s.net), linewidth=1.0,
                                zorder=5))
    for so in g.solids:
        if so.label != "pad":
            continue
        through = any(so.name.startswith(r) for r in ("Q13_", "Q14_", "Q15_", "Q16_", "RS_", "QB_", "QC_"))
        if layer == "top" or through:
            ax.add_patch(Rectangle((so.x[0], so.y[0]), so.x[1] - so.x[0], so.y[1] - so.y[0], facecolor=color(so.what),
                                   edgecolor="none", alpha=0.55, zorder=2))


def draw_bodies(ax, g, xwin, band_labels=True):
    t220, t126, t92 = TO220(), TO126(), TO92()
    X, yb = L.X, L.Y_BACK
    boxes = {"Q15": (X["Q15"], t220.D, yb, t220.A), "Q16": (X["Q16"], t220.D, yb, t220.A),
             "Q13": (X["Q13"], t126.Wb, yb, t126.Tb), "Q14": (X["Q14"], t126.Wb, yb, t126.Tb),
             "QB": (X["QB"], t92.A, yb, t92.C), "QC": (X["QC"], t92.A, yb, t92.C),
             "R_S": (X["RS"], t220.D, 0.0, t220.A)}
    for ref, (x0, w, y0, d) in boxes.items():
        ax.add_patch(Rectangle((x0 - w / 2, y0), w, d, facecolor="none", edgecolor=C["text"], linewidth=0.8,
                               linestyle=(0, (3, 2)), zorder=6))
        if band_labels and xwin[0] + 1.0 < x0 < xwin[1] - 1.0:
            ax.text(x0, -2.0, ref.replace("R_S", "$R_S$"), ha="center", va="center", zorder=7)
    for so in g.solids:
        if so.label in ("resistor", "capacitor") and so.name.endswith("_box"):
            ax.add_patch(Rectangle((so.x[0], so.y[0]), so.x[1] - so.x[0], so.y[1] - so.y[0], facecolor="none",
                                   edgecolor=C["text"], linewidth=0.6, zorder=6))


NAMES = {"RO1": "$R_{O1}$", "RO2": "$R_{O2}$", "RD": "$R_D$", "CDD": "$C_{DD}$", "CB": "$C_B$", "RL1": "$R_{L1}$",
         "RL2": "$R_{L2}$", "RF1": "$R_{F1}$", "RF2": "$R_{F2}$", "RF3": "$R_{F3}$", "CC1": "$C_{C1}$",
         "CC2": "$C_{C2}$", "RX13": "RX13", "RX14": "RX14", "RX15": "RX15", "RX16": "RX16", "C13d": "C13d",
         "C14d": "C14d", "C15d": "C15d", "C16d": "C16d", "RG": "$R_G$"}


def label(ax, g, part, dx, dy, ha="center", va="center"):
    so = next(s for s in g.solids if s.name == f"{part}_box")
    xc, yc = 0.5 * (so.x[0] + so.x[1]), 0.5 * (so.y[0] + so.y[1])
    ax.text(xc + dx, yc + dy, NAMES.get(part, part), ha=ha, va=va, zorder=7)


def heat_sink(ax, x0, x1, text=True):
    ax.add_patch(Rectangle((x0, -6.0), x1 - x0, 6.0, facecolor=C["grey_accent"], alpha=0.25, edgecolor="none",
                           zorder=0))
    if text:
        ax.text(x1 - 0.6, -3.6, "heat sink (face at $y$ = 0)", ha="right", va="center")


def main():
    MF.style()
    g = L.build(heat_sink_face=False)
    fig = plt.figure(figsize=(6.5, 7.9), constrained_layout=True)
    gs = fig.add_gridspec(3, 1, height_ratios=[38.0 / 80.0, 16.0 / 80.0, 17.2 / 32.0])
    a, bb, c = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    # (a) top layer, whole stage
    heat_sink(a, *XWIN)
    draw_copper(a, g, "top")
    draw_bodies(a, g, XWIN)
    for part, dx, dy, ha in (("RO1", 0.0, 2.6, "center"), ("RO2", 0.0, 2.6, "center"), ("CC1", 0.0, 1.5, "center"),
                             ("CC2", 0.0, 1.5, "center"), ("CB", 0.0, 1.3, "center"), ("RF1", 1.3, 0.0, "left"),
                             ("RF2", 1.3, 0.0, "left"), ("RF3", -1.3, 0.0, "right")):
        label(a, g, part, dx, dy, ha)
    for ref in ("QL1", "QL2"):
        x, y, _ = g.nodes[f"{ref}.die_C"].p
        a.text(x - 1.9, y + 1.2, ref, ha="right", va="center", zorder=7)
    xo, yo = g.nodes["out_pad"].p[:2]
    a.text(xo + 3.6, yo, "SMA", ha="left", va="center")
    a.text(33.71 - 0.6, 21.5, "bp", ha="right", va="center", color=NET_COLOR["bp"])
    a.text(61.71 + 0.6, 21.5, "bn", ha="left", va="center", color=NET_COLOR["bn"])
    a.add_patch(Rectangle((26.0, -2.6), 32.0, 16.6, facecolor="none", edgecolor=C["annotation"], linewidth=0.8,
                          linestyle=(0, (1, 1.5)), zorder=8))
    a.text(26.3, 13.6, "(c)", ha="left", va="top", color=C["annotation"])
    a.set_xlim(*XWIN)
    a.set_ylim(-6.0, 32.0)
    a.set_aspect("equal")
    a.set_ylabel("$y$ (mm)")
    a.text(0.0, 1.01, "(a) top layer", transform=a.transAxes, ha="left", va="bottom")
    # (b) bottom layer, whole stage
    heat_sink(bb, *XWIN, text=False)
    bb.add_patch(Rectangle((XWIN[0], L.POUR_Y0), XWIN[1] - XWIN[0], 10.0, facecolor=C["grey_accent"], alpha=0.35,
                           edgecolor="none", zorder=1))
    bb.text(72.0, L.POUR_Y0 + 1.1, "ground pour", ha="center", va="center")
    draw_copper(bb, g, "bot")
    yo_, yd = L.Y_O, L.Y_D
    bb.text(g.nodes["Vo1_bot"].p[0] - 0.9, yo_, "O", ha="right", va="center")
    bb.text(g.nodes["VRX15_bot"].p[0] - 0.9, yd, "D", ha="right", va="center")
    bb.text(g.nodes["c1_w"].p[0] - 0.6, L.Y_C1, "C1", ha="right", va="center")
    bb.text(g.nodes["Vc0_bot"].p[0] - 0.6, L.Y_C0, "C0", ha="right", va="center")
    bb.text(g.nodes["c2_e"].p[0] + 0.7, L.Y_C2, "C2", ha="left", va="center")
    bb.text(XWIN[1] - 0.6, -2.4, "rail strips under the heat sink", ha="right", va="center")
    xs = g.nodes["outi_star"].p
    bb.annotate("outi star", xy=(xs[0], xs[1]), xytext=(xs[0] + 4.0, 1.4), ha="left", va="center",
                arrowprops=dict(arrowstyle="-", color=C["annotation"], linewidth=0.8), zorder=8)
    bb.set_xlim(*XWIN)
    bb.set_ylim(-5.0, 11.0)
    bb.set_aspect("equal")
    bb.set_ylabel("$y$ (mm)")
    bb.text(0.0, 1.01, "(b) bottom layer, seen from above", transform=bb.transAxes, ha="left", va="bottom")
    # (c) top layer, the centre enlarged
    zx = (26.0, 58.0)
    heat_sink(c, *zx, text=False)
    draw_copper(c, g, "top")
    draw_bodies(c, g, zx)
    for node, text in (("RS.2", "outi"), ("RS.1", "out")):
        c.text(g.nodes[node].p[0], -0.8, text, ha="center", va="center", zorder=7)
    for part, dx, dy, ha in (("RX13", -0.7, -0.2, "right"), ("C13d", 1.6, 0.0, "left"), ("RD", 0.0, -1.3, "center"),
                             ("CDD", 0.0, 1.5, "center"), ("RF1", 1.3, 0.0, "left")):
        label(c, g, part, dx, dy, ha)
    xs = g.nodes["star_top"].p
    c.annotate("outi star (via)", xy=(xs[0], xs[1]), xytext=(37.5, 11.4), ha="center", va="center",
               arrowprops=dict(arrowstyle="-", color=C["annotation"], linewidth=0.8), zorder=8)
    c.annotate("to the SMA", xy=(xo, 12.6), xytext=(xo + 2.8, 12.6), ha="left", va="center",
               arrowprops=dict(arrowstyle="-", color=C["annotation"], linewidth=0.8), zorder=8)
    p = g.nodes["Vc2_top"].p
    c.annotate("via to C2", xy=(p[0], p[1]), xytext=(30.6, 10.2), ha="center", va="center",
               arrowprops=dict(arrowstyle="-", color=C["annotation"], linewidth=0.8), zorder=8)
    p = g.nodes["Vc1_top"].p
    c.text(p[0] + 0.7, p[1] - 0.5, "via to C1", ha="left", va="center", zorder=8)
    # vias down to row D, tagged with their net
    for node, net, dx, dy, ha in (("VQCC_top", "d1", 0.75, 0.5, "left"), ("VQ13E_top", "d1", 0.75, 0.5, "left"),
                                  ("Vd1_top", "d1", 0.6, -1.0, "left"), ("Vd2_top", "d2", 0.8, 0.2, "left")):
        p = g.nodes[node].p
        c.text(p[0] + dx, p[1] + dy, net, ha=ha, va="center", color=NET_COLOR[net], zorder=8)
    c.set_xlim(*zx)
    c.set_ylim(-2.6, 14.6)
    c.set_aspect("equal")
    c.set_xlabel("$x$ along the heat sink (mm)")
    c.set_ylabel("$y$ (mm)")
    c.text(0.0, 1.01, "(c) top layer around the drivers, enlarged", transform=c.transAxes, ha="left", va="bottom")
    MF.export(fig, "fig21_layout_plan")
    print("fig21 done")


if __name__ == "__main__":
    main()
