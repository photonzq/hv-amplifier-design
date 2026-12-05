"""Noise figure of design A, from sim/results/noise_budget.json only (run noise_budget.py first):

fig20_noise_budget  (a) output noise density against frequency for the ideal source, ngspice's
                    breakdown by group (the cascodes and the output stage with R_S merged into one
                    curve), ngspice's total, the analytical total, and the band that the
                    transistors' base-current 1/f noise adds to the total for the two slopes of the
                    extrapolation (1 and 1.83);
                    (b) the low-frequency end: the white total, the total with the transistors' 1/f
                    noise, and the resistors' excess noise alone for three resistor technologies,
                    with the front end at its operating point and R_F, R_G with the output held at
                    100 V DC;
                    (c) each group's rms contribution to 10 MHz, analytical and ngspice, with
                    ngspice's share of the total noise power.

Style and export as in make_figures.py.

Usage: python make_noise_figure.py
"""
import json
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, LogFormatterMathtext, NullFormatter

import make_figures as MF

C = MF.COLORS
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sim" / "results" / "noise_budget.json"

# groups as in noise_budget.GROUPS; the last two are merged in panel (a)
NAMES = {"feedback network": r"Feedback network $R_F$, $R_G$",
         "emitter resistors": r"Emitter resistors $R_E$",
         "input transistors": "Input transistors Q1–Q4",
         "tail sources": "Tail sources QTN, QTP",
         "collector loads": r"Collector loads $R_C$",
         "voltage amplifier": "Voltage amplifier Q9, Q10",
         "cascodes": "Cascodes",
         "output stage and RS": r"Output stage and $R_S$"}
CURVES = [("feedback network",), ("emitter resistors",), ("input transistors",), ("tail sources",),
          ("collector loads",), ("voltage amplifier",), ("cascodes", "output stage and RS")]
COLS = [C["primary"], C["warm_accent"], C["cool_accent"], C["purple_accent"], C["teal_accent"],
        C["brown_accent"], C["grey_accent"]]
TECH = [("metal-film MELF (MMB 0207)", "metal-film MELF", C["primary"]),
        ("thin-film chip (TNPW1206)", "thin-film chip", C["teal_accent"]),
        ("thick-film chip (CRCW1206)", "thick-film chip", C["brown_accent"])]


def log_ticks(ax, values):
    ax.yaxis.set_major_locator(FixedLocator(values))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.yaxis.set_minor_formatter(NullFormatter())


def psd_panel(ax, d):
    f = np.array(d["f"])
    for names, col in zip(CURVES, COLS):
        s2 = sum(np.array(d["groups"][g]["spice_density_out"]) ** 2 for g in names)
        label = NAMES[names[0]] if len(names) == 1 else "Cascodes, output stage, $R_S$"
        ax.loglog(f, np.sqrt(s2) * 1e9, color=col, linewidth=1.5, label=label)
    lo = np.array(d["flicker"]["1.0"]["spice_total_with_flicker"]) * 1e9
    hi = np.array(d["flicker"]["1.83"]["spice_total_with_flicker"]) * 1e9
    ax.fill_between(f, lo, hi, color=C["highlight"], alpha=0.6, linewidth=0,
                    label="Total with transistor 1/f", zorder=0)
    ax.loglog(f, np.array(d["spice_total"]) * 1e9, color=C["text"], linewidth=1.5, label="Total, ngspice")
    ax.loglog(f, np.array(d["analytical_total"]) * 1e9, color=C["neutral"], linewidth=1.5, linestyle=MF.DASH,
              label="Total, analytical")
    ax.set_xlim(10, 1e8)
    ax.set_ylim(0.5, 2e4)
    log_ticks(ax, [1, 10, 100, 1000, 10000])
    ax.xaxis.set_major_formatter(LogFormatterMathtext())
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel(r"Output noise density (nV/$\sqrt{\mathrm{Hz}}$)")
    ax.legend(loc="lower left", ncol=2, handlelength=2.6, columnspacing=1.2)


def low_panel(ax, d):
    f = np.array(d["f"])
    h = np.array(d["h"])
    m = f <= 1e6
    white = np.array(d["spice_total"]) * 1e9
    lo = np.array(d["flicker"]["1.0"]["spice_total_with_flicker"]) * 1e9
    hi = np.array(d["flicker"]["1.83"]["spice_total_with_flicker"]) * 1e9
    ax.fill_between(f[m], lo[m], hi[m], color=C["highlight"], alpha=0.6, linewidth=0, label="_nolegend_", zorder=0)
    l1, = ax.loglog(f[m], white[m], color=C["text"], linewidth=1.5, label="White noise only")
    l2, = ax.loglog(f[m], lo[m], color=C["warm_accent"], linewidth=1.5, label="Transistor 1/f, slope 1")
    l3, = ax.loglog(f[m], hi[m], color=C["warm_accent"], linewidth=1.5, linestyle=MF.DASH,
                    label="Transistor 1/f, slope 1.83")
    rx = d["resistor_excess"]["tech"]
    lines = []
    for key, label, col in TECH:
        c = rx[key]["C_front_V2"] + rx[key]["C_feedback_V2"]
        ln, = ax.loglog(f[m], np.sqrt(c / f[m]) * h[m] * 1e9, color=col, linewidth=1.5, linestyle=MF.DASH,
                        label=f"Resistors, {label}")
        lines.append(ln)
    ax.set_xlim(10, 1e6)
    ax.set_ylim(0.3, 2e4)
    log_ticks(ax, [1, 10, 100, 1000, 10000])
    ax.xaxis.set_major_formatter(LogFormatterMathtext())
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel(r"Output noise density (nV/$\sqrt{\mathrm{Hz}}$)")
    leg = ax.legend(handles=[l1, l2, l3], loc="upper right", handlelength=2.6)
    ax.add_artist(leg)
    ax.legend(handles=lines, loc="lower left", handlelength=2.6)


SHORT = {"feedback network": r"$R_F$, $R_G$", "emitter resistors": r"$R_E$", "input transistors": "Q1–Q4",
         "tail sources": "QTN, QTP", "collector loads": r"$R_C$", "voltage amplifier": "Q9, Q10",
         "cascodes": "Cascodes", "output stage and RS": r"Output, $R_S$"}
BAR_COLS = COLS[:6] + [C["grey_accent"], C["grey_accent"]]


def bar_panel(ax, d):
    groups = list(NAMES)
    an = [d["groups"][g]["an_rms10M_uV"] for g in groups]
    sp = [d["groups"][g]["spice_rms10M_uV"] for g in groups]
    tot = d["spice_rms_uV"][str(1e7)]
    y = np.arange(len(groups))[::-1]
    ax.barh(y, sp, height=0.6, color=BAR_COLS, label="_nolegend_")
    mk, = ax.plot(an, y, linestyle="none", marker="|", markersize=11, markeredgewidth=1.5, color=C["text"],
                  label="Analytical")
    bar = Patch(facecolor="white", edgecolor=C["text"], linewidth=0.8, label="ngspice (bars)")
    for yi, v in zip(y, sp):
        ax.text(v + 6, yi, f"{100 * (v / tot) ** 2:.0f} %", va="center", ha="left")
    ax.set_yticks(y)
    ax.set_yticklabels([SHORT[g] for g in groups])
    ax.tick_params(axis="y", which="both", right=False, left=False)
    ax.set_xlim(0, 300)
    ax.set_ylim(-0.7, len(groups) - 0.3)
    ax.set_xlabel(r"rms contribution to 10 MHz ($\mu$V)")
    ax.legend(handles=[bar, mk], loc="lower right")


def main():
    MF.style()
    d = json.loads(DATA.read_text(encoding="utf-8"))["ideal"]
    fig = plt.figure(figsize=(6.5, 6.4), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.05])
    a = fig.add_subplot(gs[0, :])
    b = fig.add_subplot(gs[1, 0])
    c = fig.add_subplot(gs[1, 1])
    psd_panel(a, d)
    low_panel(b, d)
    bar_panel(c, d)
    for ax, tag in ((a, "(a)"), (b, "(b)")):
        ax.text(0.02, 0.97, tag, transform=ax.transAxes, va="top", ha="left")
    c.text(0.98, 0.97, "(c)", transform=c.transAxes, va="top", ha="right")
    MF.export(fig, "fig20_noise_budget")
    print("fig20 done; total rms to 10 MHz", round(d["spice_rms_uV"][str(1e7)], 1), "uV")


if __name__ == "__main__":
    main()
