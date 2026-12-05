"""Figures of Section 3.5.

fig_pole_plan_designA: design A's loop gain from the simulation (Middlebrook double injection,
from pole_budget.py) overlaid with the analytical pole plan (from pole_plan.py), with the
single-pole limit of Eq. (22), the 50 deg margin line, the dominant pole f_d (Eq. 32), the output
stage's effective pole f_os for each load (Eq. 36) and the band of the other non-dominant poles.

fig_pole_plan_cc_tradeoff: the analytical phase margin (no load and 10 nF) and the slew rate
against the compensation capacitors CC1 = CC2, with the simulated values at the chosen 3 pF.

Reference lines (0 dB, margin, frequency markers) are drawn thinner than the 1.5 pt data curves
so that they read as guides, not data.

Usage: python make_pole_figure.py
"""
import json
import math

import matplotlib.pyplot as plt
import numpy as np

from make_figures import COLORS, DASH, ROOT, export, style

RES = ROOT / "sim" / "results"
DOT = (0, (1, 2))
MARGIN = 50.0


def bode():
    spice = json.loads((RES / "pole_budget.json").read_text(encoding="utf-8"))
    plan = json.loads((RES / "pole_plan.json").read_text(encoding="utf-8"))
    fig, (am, ap) = plt.subplots(2, 1, figsize=(4.2, 4.9), sharex=True, constrained_layout=True)
    cases = [("A_0pF", "no load", COLORS["primary"]), ("A_10000pF", "10 nF", COLORS["warm_accent"])]
    for key, label, color in cases:
        c = spice["curves"][key]
        f = np.array(c["f"])
        am.semilogx(f, 20 * np.log10(c["mag_t"]), color=color, linewidth=1.5, label=f"simulated, {label}")
        ap.semilogx(f, c["ph_t"], color=color, linewidth=1.5)
        p = plan["loads"][key]
        fa = np.array(p["f"])
        am.semilogx(fa, 20 * np.log10(p["t_mag"]), color=color, linewidth=1.5, linestyle=DASH,
                    label=f"analytical, {label}")
        ap.semilogx(fa, p["t_ph"], color=color, linewidth=1.5, linestyle=DASH)
        # crossover of the simulated loop gain (first sweep point below 0 dB), on its phase curve
        k = int(np.nonzero(np.array(c["mag_t"]) < 1)[0][0])
        ap.plot(f[k], c["ph_t"][k], marker="o", markersize=4, color=color, linestyle="none")
        # the output stage's effective pole for this load (Eq. 36)
        ap.axvline(p["analytic"]["f_os"], color=color, linewidth=1.0, linestyle=DOT)
    a0 = plan["loads"]["A_0pF"]["analytic"]
    fl = np.logspace(4, math.log10(3e8), 200)
    am.semilogx(fl, 20 * np.log10(a0["beta"] * a0["gm_tot"] / (2 * math.pi * fl * a0["c_node"])),
                color=COLORS["neutral"], linewidth=1.0, label="single-pole limit, Eq. (22)")
    am.axhline(0, color=COLORS["annotation"], linewidth=0.8)
    # the dominant pole (Eq. 32)
    ap.axvline(plan["f_d_Hz"], color=COLORS["annotation"], linewidth=1.0, linestyle=DOT)
    ap.text(plan["f_d_Hz"] * 1.15, -20, "$f_d$", ha="left", va="top", color=COLORS["text"])
    lo = min(a0["f_a1"], a0["f_t5"], a0["f_t11"], a0["f_fb"])
    hi = max(a0["f_a1"], a0["f_t5"], a0["f_t11"], a0["f_fb"])
    ap.axvspan(lo, hi, color=COLORS["highlight"], alpha=0.24, linewidth=0, zorder=0)
    ap.text(2.9e8, -150, "front-end\npoles", ha="right", va="top", color=COLORS["text"])
    ap.text(2.45e7, -20, "$f_{os}$", ha="center", va="top", color=COLORS["text"])
    ap.axhline(MARGIN - 180, color=COLORS["annotation"], linewidth=0.8)
    ap.text(150, MARGIN - 176, f"{MARGIN:.0f}° margin", ha="left", va="bottom", color=COLORS["annotation"])
    am.set_ylabel("Loop gain $|T|$ (dB)")
    ap.set_ylabel("Phase of $T$ (degrees)")
    ap.set_xlabel("Frequency (Hz)")
    am.set_xlim(100, 3e8)
    am.set_ylim(-55, 75)
    ap.set_ylim(-200, 0)
    ap.set_yticks([-180, -135, -90, -45, 0])
    am.legend(loc="lower left")
    export(fig, "fig_pole_plan_designA")


def tradeoff():
    plan = json.loads((RES / "pole_plan.json").read_text(encoding="utf-8"))
    spice = json.loads((RES / "pole_budget.json").read_text(encoding="utf-8"))["summary"]
    rows = plan["compensation_trade"]
    cc = np.array([r["cc_pF"] for r in rows])
    fig, (axm, axs) = plt.subplots(2, 1, figsize=(4.2, 4.2), sharex=True, constrained_layout=True)
    axm.plot(cc, [r["pm_0"] for r in rows], color=COLORS["primary"], linewidth=1.5, label="analytical, no load")
    axm.plot(cc, [r["pm_10n"] for r in rows], color=COLORS["warm_accent"], linewidth=1.5,
             label="analytical, 10 nF")
    axm.plot([3.0], [spice["A_0pF"]["pm_deg"]], marker="o", markersize=5, color=COLORS["primary"],
             markerfacecolor="white", linestyle="none", label="simulated, no load")
    axm.plot([3.0], [spice["A_10000pF"]["pm_deg"]], marker="o", markersize=5, color=COLORS["warm_accent"],
             markerfacecolor="white", linestyle="none", label="simulated, 10 nF")
    axm.axhline(MARGIN, color=COLORS["annotation"], linewidth=0.8)
    axm.text(5.9, MARGIN - 1.5, f"{MARGIN:.0f}°", ha="right", va="top", color=COLORS["annotation"])
    axs.plot(cc, [r["slew_V_us"] for r in rows], color=COLORS["neutral"], linewidth=1.5,
             label="Eq. (23), scaled from 3 pF")
    axs.plot([3.0], [2278], marker="o", markersize=5, color=COLORS["neutral"], markerfacecolor="white",
             linestyle="none", label="simulated")
    axs.axhline(1257, color=COLORS["annotation"], linewidth=0.8)
    axs.text(5.9, 1257 + 80, "full swing at 2 MHz, Eq. (1)", ha="right", va="bottom", color=COLORS["annotation"])
    for ax in (axm, axs):
        ax.axvline(3.0, color=COLORS["annotation"], linewidth=0.8, linestyle=DASH, zorder=0)
    axm.set_ylabel("Phase margin (degrees)")
    axs.set_ylabel("Slew rate (V/µs)")
    axs.set_xlabel("CC1 = CC2 (pF)")
    axm.set_xlim(0, 6)
    axm.set_ylim(20, 80)
    axs.set_ylim(0, 4500)
    axm.legend(loc="lower right")
    axs.legend(loc="upper right")
    export(fig, "fig_pole_plan_cc_tradeoff")


def main():
    style()
    bode()
    tradeoff()
    print("figures written")


if __name__ == "__main__":
    main()
