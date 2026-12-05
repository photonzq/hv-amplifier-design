"""Figure 33 of Section 5.14, from closed-form numbers and a saved run only (no simulation):

fig19_lead_inductance  (a) the base inductance at which each driver's loop meets the oscillation
                       condition, against a resistor in series with the driver's base, for the
                       NPN half (KSC3503 into MJE15034) and the PNP half (KSA1381 into MJE15035),
                       without load and with a large load, from the full half-circuit expression
                       of scripts/lead_inductance_numbers.py;
                       (b) the current limiter's sense voltage on design A's rising edge into
                       300 pF, from the saved step run, without and with 10 nH and 20 nH in the
                       sense loop (Eq. (66))

Style and export as in make_figures.py.

Usage: python make_lead_inductance_figure.py
"""
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullFormatter

import lead_inductance_numbers as LI
import make_figures as MF

C = MF.COLORS


def edge_panel(ax, edge):
    styles = {0: (C["primary"], "-"), 10: (C["warm_accent"], MF.DASH), 20: (C["cool_accent"], MF.DASH)}
    for ls, v in edge["sense"].items():
        col, ls_style = styles[ls]
        label = "no inductance" if ls == 0 else f"{ls} nH in the sense loop"
        ax.plot(edge["t_ns"], v * 1e3, color=col, linestyle=ls_style, linewidth=1.5, label=label)
    ax.axhline(edge["peak"] * 1e3, color=C["neutral"], linestyle=":", linewidth=1.0, label="_nolegend_")
    ax.text(118, edge["peak"] * 1e3 + 12, "peak without inductance:\nlimiter draws 1.0 mA", ha="center",
            va="bottom", fontsize=7, color=C["text"])
    ax.set_xlim(-10, 160)
    ax.set_ylim(-50, 1050)
    ax.set_xlabel("Time after the input edge (ns)")
    ax.set_ylabel("Limiter's sense voltage (mV)")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.92), fontsize=7, handlelength=2.6)


def threshold_panel(ax, r_x, thr):
    styles = {("NPN half", "open"): (C["primary"], "-"), ("NPN half", "loaded"): (C["primary"], MF.DASH),
              ("PNP half", "open"): (C["warm_accent"], "-"), ("PNP half", "loaded"): (C["warm_accent"], MF.DASH)}
    names = {"open": "no load", "loaded": "large load"}
    for key, l_crit in thr.items():
        col, ls_style = styles[key]
        ax.semilogy(r_x, l_crit * 1e9, color=col, linestyle=ls_style, linewidth=1.5,
                    label=f"{key[0]}, {names[key[1]]}")
    ax.axhspan(10, 30, color=C["highlight"], alpha=0.24, linewidth=0, label="_nolegend_", zorder=0)
    ax.text(30, 17.3, "TO-126 lead plus trace, 10–30 nH", ha="center", va="center", fontsize=7, color=C["text"])
    ax.set_xlim(0, 50)
    ax.set_ylim(5, 1500)
    ax.yaxis.set_major_locator(FixedLocator([10, 30, 100, 300, 1000]))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel(r"Resistor in series with each driver's base, $R_x$ ($\Omega$)")
    ax.set_ylabel("Threshold base inductance (nH)")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.31), fontsize=7, handlelength=2.6)


def main():
    MF.style()
    edge, r_x, thr = LI.figure_data()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.1), constrained_layout=True)
    threshold_panel(a1, r_x, thr)
    edge_panel(a2, edge)
    for ax, tag in ((a1, "(a)"), (a2, "(b)")):
        ax.text(0.03, 0.95, tag, transform=ax.transAxes, va="top", ha="left")
    MF.export(fig, "fig19_lead_inductance")
    print("fig19 done")


if __name__ == "__main__":
    main()
