"""The response at a 300 pF load fed through a coaxial cable from the amplifier's 47 ohm series
resistor, for five cable impedances and four lengths (cable_options.response: an ideal source behind
R_S, a lossless line, the load capacitor).  No simulation.

fig27_cable_resonance  four panels, one per length (0.5, 1, 2 and 5 m); in each, |V_load / V_amp| in dB
                       against frequency for RG-58 (50 ohm), RG-59 (75 ohm), RG-62 (93 ohm), RG-63
                       (125 ohm) and RG-114 (185 ohm), with the 47 ohm and 300 pF of Eq. (5) without
                       cable as the dashed reference.

Style and export as in make_figures.py (Arial 8 pt, 1.5 pt curves, 600 dpi PNG and PDF).

Usage: python make_cable_figure.py
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, NullFormatter

import cable_options as CO
import make_figures as MF

C = MF.COLORS
# ordered from the lowest to the highest impedance: blue through purple to red (the guide's palette)
CABLE_COLORS = {"RG-58": "#385C9E", "RG-59": "#7891B8", "RG-62": "#6B5B95", "RG-63": "#BE7773", "RG-114": "#9E403D"}
F = np.logspace(np.log10(5e5), np.log10(5e7), 1500)


def main():
    MF.style()
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 5.0), constrained_layout=True, sharex=True, sharey=True)
    for ax, ln, tag in zip(axs.flat, (0.5, 1.0, 2.0, 5.0), "abcd"):
        h0 = 1 / (1 + 1j * 2 * np.pi * F * CO.R_S_DEFAULT * CO.C_L)
        ax.plot(F / 1e6, 20 * np.log10(np.abs(h0)), color=C["neutral"], lw=1.5, ls=(0, (5, 2)))
        for name, (z0, cp) in CO.CABLES.items():
            h, _ = CO.response(z0, cp, ln, CO.R_S_DEFAULT, f=F)
            ax.plot(F / 1e6, 20 * np.log10(np.abs(h)), color=CABLE_COLORS[name], lw=1.5)
        ax.set_xscale("log")
        ax.set_xlim(0.5, 50)
        ax.set_ylim(-15, 12)
        ax.axhline(0, color=C["annotation"], lw=0.6, zorder=0)
        ax.axhline(-3, color=C["annotation"], lw=0.6, ls=(0, (5, 2)), zorder=0)
        ax.xaxis.set_major_locator(FixedLocator([0.5, 1, 2, 5, 10, 20, 50]))
        ax.xaxis.set_minor_formatter(NullFormatter())
        ax.set_xticklabels(["0.5", "1", "2", "5", "10", "20", "50"])
        ax.text(0.03, 0.96, f"({tag}) {ln:g} m", transform=ax.transAxes, ha="left", va="top")
    for ax in axs[1]:
        ax.set_xlabel("Frequency (MHz)")
    for ax in axs[:, 0]:
        ax.set_ylabel("Load voltage / amplifier output (dB)")
    handles = [Line2D([], [], color=CABLE_COLORS[n], lw=1.5) for n in CO.CABLES]
    labels = [f"{n}, {CO.CABLES[n][0]:g} Ω, {CO.CABLES[n][1]:g} pF/m" for n in CO.CABLES]
    handles.append(Line2D([], [], color=C["neutral"], lw=1.5, ls=(0, (5, 2))))
    labels.append("No cable: 47 Ω and 300 pF, Eq. (5)")
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False, handlelength=2.0,
               columnspacing=1.2)
    MF.export(fig, "fig27_cable_resonance")
    print("fig27 done")


if __name__ == "__main__":
    main()
