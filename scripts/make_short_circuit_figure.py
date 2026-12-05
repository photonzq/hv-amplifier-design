"""Figure of Section 5.13, from closed-form numbers only (no simulation):

fig18_short_circuit   (a) the MJE15034's DC and 100 ms safe-operating lines (data sheet Fig. 2,
                      case at 25 C) with the operating points of a short behind R_S (Eq. 53),
                      the path of a full-scale step into a large capacitor at the 1.2 A limit
                      (Eq. 57), and the specified 300 pF load's own stress points;
                      (b) the junction temperature of each output device after a 75 W short from
                      full power with the case at 60 C (Eq. 55, data-sheet thermal responses)

Style and export as in make_figures.py.

Usage: python make_short_circuit_figure.py
"""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator, LogFormatterMathtext, NullFormatter

import make_figures as MF
import short_circuit_numbers as S

C = MF.COLORS


def soa_panel(ax):
    v_dc, i_dc = MF.soa_line()
    ax.loglog(v_dc, i_dc, color=C["neutral"], linewidth=1.5, label="DC line")
    v100 = np.logspace(np.log10(28.0), np.log10(350.0), 200)
    ax.loglog(v100, [S.loglog(v, S.MJE_100MS) for v in v100], color=C["neutral"], linestyle=MF.DASH,
              linewidth=1.5, label="100 ms line")
    rt = S.R_S + S.R_O
    i = np.logspace(np.log10(0.02), np.log10(S.I_LIM[1]), 200)
    ax.loglog(S.V_RAIL - i * rt, i, color=C["primary"], linewidth=1.5, label="Short, DC command")
    for il in S.I_LIM:
        ax.plot(S.V_RAIL - il * rt, il, "o", color=C["primary"], markersize=4)
    il = S.I_LIM[1]
    vce0, vce1 = S.V_RAIL + S.V_P - il * rt, S.V_RAIL - S.V_P - il * S.R_O
    ax.loglog([vce0, vce1], [il, il], color=C["warm_accent"], linewidth=1.5, label="Step into large C")
    ax.annotate("", xy=(vce1 * 1.6, il), xytext=(vce1 * 2.6, il),
                arrowprops=dict(arrowstyle="->", color=C["warm_accent"], linewidth=1.2))
    ax.plot(164.0, 0.30, "o", color=C["cool_accent"], markersize=4, label="300 pF, sine peak")
    ax.plot(S.V_RAIL + S.V_P - 0.66 * rt, 0.66, "s", color=C["cool_accent"], markersize=4,
            label="300 pF, step start")
    ax.text(73.0, 0.60, "0.9 A", color=C["primary"], ha="center", va="center", fontsize=7)
    ax.text(S.V_RAIL - S.I_LIM[1] * rt, S.I_LIM[1] * 1.15, "1.2 A", color=C["primary"], ha="center",
            va="bottom", fontsize=7)
    ax.set_xlim(10, 400)
    ax.set_ylim(0.03, 10)
    ax.xaxis.set_major_locator(FixedLocator([10, 20, 50, 100, 200]))
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.yaxis.set_major_formatter(LogFormatterMathtext())
    ax.set_xlabel("Collector-emitter voltage (V)")
    ax.set_ylabel("Collector current (A)")
    ax.legend(loc="lower left", fontsize=7, handlelength=2.2)


def thermal_panel(ax):
    t = np.logspace(-5, 0, 400)
    styles = {"MJE15034": C["primary"], "FDD5N50NZ": C["warm_accent"], "FQP3P50": C["cool_accent"]}
    t_case = 60.0
    for name, rjc, p0, zc in S.DEVICES:
        tj = [t_case + p0 * rjc + (75.0 - p0) * S.loglog(x, zc) for x in t]
        ax.semilogx(t * 1e3, tj, color=styles[name], linewidth=1.5, label=name)
    ax.axhline(S.T_JMAX, color=C["neutral"], linestyle=MF.DASH, linewidth=1.5, label="150 °C")
    ax.axvspan(0.3, 1.0, color=C["highlight"], alpha=0.24, linewidth=0, label="_nolegend_", zorder=0)
    ax.text(0.55, 191, "shutdown\n0.3–1 ms", ha="center", va="top", fontsize=7, color=C["text"])
    ax.set_xlim(1e-2, 1e3)
    ax.set_ylim(80, 200)
    ax.xaxis.set_major_formatter(LogFormatterMathtext())
    ax.set_xlabel("Time after the short (ms)")
    ax.set_ylabel("Junction temperature (°C)")
    ax.legend(loc="lower right", fontsize=7, handlelength=2.2)


def main():
    MF.style()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.1), constrained_layout=True)
    soa_panel(a1)
    thermal_panel(a2)
    for ax, tag in ((a1, "(a)"), (a2, "(b)")):
        ax.text(0.97, 0.95, tag, transform=ax.transAxes, va="top", ha="right")
    MF.export(fig, "fig18_short_circuit")
    print("fig18 done")


if __name__ == "__main__":
    main()
