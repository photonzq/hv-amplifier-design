"""Design A simulated with the boards' capacitance, from sim/results/board_capacitance_sim.json only (run
board_capacitance_sim.py first):

fig24_board_capacitance  every simulated case against its node capacitance C_node of Eq. (88):
                         (a) the slew rate of the +-100 V step without load, rising and falling
                         edges, with the closed form 2278 V/us x 13.43 pF / C_node (dashed)
                         and the 1257 V/us of Eq. (1); (b) the lowest phase margin over the four loads
                         (0, 300 pF, 1 nF, 10 nF), with the 50 deg aim; (c) the closed loop's
                         -3 dB frequency without load, with the 10 MHz target; (d) the THD of the
                         full-power 2 MHz sine into 300 pF.  Colours follow Figure 38's boards;
                         circles have CC1 = CC2 = 0, squares CC1 = CC2 = 3 pF, the triangle is the
                         7628 board with the planes beneath the node.

Style and export as in make_figures.py.

Usage: python make_board_capacitance_figure.py
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

import make_figures as MF

C = MF.COLORS
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sim" / "results" / "board_capacitance_sim.json"
SLEW_0, C_NODE_0, SLEW_NEED = 2278.0, 13.43, 1257.0

# case key: (legend label, colour, marker)
STYLE = {
    "design": ("Design, no board, CC1 = CC2 = 3 pF", C["neutral"], "D"),
    "2L_cc3": ("Two-layer, CC1 = CC2 = 3 pF", C["grey_accent"], "s"),
    "2L": ("Two-layer, CC1 = CC2 = 0", C["grey_accent"], "o"),
    "7628": ("7628, planes beneath the node", C["primary"], "^"),
    "7628_cut": ("7628, node cut out", C["primary"], "o"),
    "7628_cut_cc3": ("7628, node cut out, CC1 = CC2 = 3 pF", C["primary"], "s"),
    "2116_cut": ("2116, node cut out", C["teal_accent"], "o"),
    "3313_cut": ("3313, node cut out", C["purple_accent"], "o"),
    "1080_cut": ("1080, node cut out", C["warm_accent"], "o"),
}


def reference(ax, y, text, va="bottom"):
    ax.axhline(y, color=C["annotation"], linewidth=1.0, linestyle=(0, (5, 2)), zorder=0)
    ax.text(0.98, y, text, transform=ax.get_yaxis_transform(), ha="right", va=va, color=C["annotation"])


def main():
    MF.style()
    d = json.loads(DATA.read_text(encoding="utf-8"))
    keys = [k for k in STYLE if k in d]
    cn = {k: d[k]["closed_form"]["C_node_pF"] for k in keys}
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 5.4), constrained_layout=True, sharex=True)
    a, b, c, e = axs.flat
    for k in keys:
        label, col, mk = STYLE[k]
        r = d[k]
        st = r["step"]["0pF"]
        a.plot([cn[k]] * 2, [st["rise"]["slew_V_per_us"], st["fall"]["slew_V_per_us"]], linestyle="none",
               marker=mk, color=col, markersize=5, label=label)
        b.plot(cn[k], min(v["pm_deg"] for v in r["loop"].values()), linestyle="none", marker=mk, color=col,
               markersize=5)
        c.plot(cn[k], r["ac"]["0pF"]["f3_Hz"] / 1e6, linestyle="none", marker=mk, color=col, markersize=5)
        e.plot(cn[k], r["sine2M"]["300pF"]["thd_pct"], linestyle="none", marker=mk, color=col, markersize=5)
    x = np.linspace(11.5, 40.0, 200)
    a.plot(x, SLEW_0 * C_NODE_0 / x, color=C["text"], linewidth=1.0, linestyle=(0, (5, 2)), zorder=0)
    reference(a, SLEW_NEED, "1257 V/µs, Eq. (1)")
    a.set_ylabel("Slew rate, ±100 V step (V/µs)")
    a.set_ylim(600, 2600)
    reference(b, 50.0, "50° aim")
    b.set_ylabel("Lowest phase margin, 0 pF to 10 nF (°)")
    b.set_ylim(40, 95)
    reference(c, 10.0, "10 MHz target")
    c.set_ylabel("Closed-loop −3 dB frequency, no load (MHz)")
    c.set_ylim(0, 15)
    e.set_ylabel("THD at 2 MHz, full power, 300 pF (%)")
    e.set_ylim(0, 3.0)
    for ax, tag in zip(axs.flat, "abcd"):
        ax.set_xlim(11, 40)
        ax.text(0.98, 0.97, f"({tag})", transform=ax.transAxes, ha="right", va="top")
    for ax in (c, e):
        ax.set_xlabel("$C_{\\mathrm{node}}$, Eq. (88) (pF)")
    handles = [Line2D([], [], linestyle="none", marker=STYLE[k][2], color=STYLE[k][1], markersize=5) for k in keys]
    labels = [STYLE[k][0] for k in keys]
    handles.append(Line2D([], [], color=C["text"], linewidth=1.0, linestyle=(0, (5, 2))))
    labels.append("Slew rate, closed form, Eq. (23)")
    fig.legend(handles, labels, loc="outside lower center", ncol=3, handlelength=1.6,
               columnspacing=1.2, frameon=False)
    MF.export(fig, "fig24_board_capacitance")
    print("fig24 done")


if __name__ == "__main__":
    main()
