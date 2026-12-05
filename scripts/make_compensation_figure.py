"""Design A on the boards with its front end adjusted, from sim/results/board_capacitance_sim.json,
pole_rearrangement_sim.json and vas_idle_sweep.json only (run those scripts first):

  (a) the THD of the full-power 2 MHz sine into 300 pF against the VAS's idle current: the design
      without board, each board with the design's front end, with G_m raised alone (R_E lowered),
      and with the whole front end scaled by k and the tail current then raised in steps
      (vas_idle_sweep.py).  Filled markers: the third harmonic has the VAS's sign (phase against
      the fundamental within +-90 deg); open markers: the capacitance's sign.
  (b) the slew rate of the +-100 V step without load (mean of both edges) against the same current,
      with the 1257 V/us of Eq. (1).

Style and export as in make_figures.py: fig25_board_compensation in the figures folder, or, with a folder
given as the argument, board_compensation.png and .pdf there.

Usage: python make_compensation_figure.py [output folder]
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import hvamp_sim as H
import make_figures as MF

C = MF.COLORS
BOARD_STYLE = {"2L": ("Two-layer board", C["grey_accent"]), "7628_cut": ("7628, node cut out", C["primary"])}


def mean_slew(step):
    return 0.5 * (step["0pF"]["rise"]["slew_V_per_us"] + step["0pF"]["fall"]["slew_V_per_us"])


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else MF.FIG
    MF.style()
    bs = json.loads((H.RESULTS / "board_capacitance_sim.json").read_text(encoding="utf-8"))
    pr = json.loads((H.RESULTS / "pole_rearrangement_sim.json").read_text(encoding="utf-8"))
    sw = json.loads((H.RESULTS / "vas_idle_sweep.json").read_text(encoding="utf-8"))
    idle0 = 6.96          # mA, design A's VAS idle current (pole_rearrangement_sim.py's operating point)
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.5, 3.0), constrained_layout=True)
    # the design and the unchanged boards
    a.plot(idle0, bs["design"]["sine2M"]["300pF"]["thd_pct"], "D", color=C["neutral"], ms=5)
    b.plot(idle0, mean_slew(bs["design"]["step"]), "D", color=C["neutral"], ms=5)
    for board, (label, col) in BOARD_STYLE.items():
        a.plot(idle0, bs[board]["sine2M"]["300pF"]["thd_pct"], "o", color=col, ms=5, mfc="white")
        b.plot(idle0, mean_slew(bs[board]["step"]), "o", color=col, ms=5, mfc="white")
        g = pr[f"{board}_gm"]
        a.plot(g["op_detail"]["i_q9_A"] * 1e3, g["sine2M"]["300pF"]["thd_pct"], "^", color=col, ms=5)
        b.plot(g["op_detail"]["i_q9_A"] * 1e3, mean_slew(g["step"]), "^", color=col, ms=5)
        pts = sorted((r for r in sw.values() if r["board"] == board), key=lambda r: r["op"]["i_q9_A"])
        x = [r["op"]["i_q9_A"] * 1e3 for r in pts]
        a.plot(x, [r["sine"]["thd_pct"] for r in pts], "-", color=col, lw=1.5)
        b.plot(x, [0.5 * sum(r["slew_V_per_us"]) for r in pts], "-", color=col, lw=1.5)
        for r, xi in zip(pts, x):
            vas_sign = abs(r["sine"]["h3_phase_deg"]) < 90
            a.plot(xi, r["sine"]["thd_pct"], "s", color=col, ms=5, mfc=col if vas_sign else "white")
            b.plot(xi, 0.5 * sum(r["slew_V_per_us"]), "s", color=col, ms=5)
    for ax in (a, b):
        ax.set_xlabel("VAS idle current (mA)")
        ax.set_xlim(5.5, 22.5)
    a.set_ylabel("THD at 2 MHz, full power, 300 pF (%)")
    a.set_ylim(0, 2.2)
    b.set_ylabel("Slew rate, ±100 V step, no load (V/µs)")
    b.set_ylim(1000, 3600)
    b.axhline(1257, color=C["annotation"], lw=1.5, ls=(0, (5, 2)), zorder=0)
    b.text(0.97, 1257 + 40, "1257 V/µs, Eq. (1)", transform=b.get_yaxis_transform(), ha="right", va="bottom",
           color=C["annotation"])
    for ax, tag in ((a, "a"), (b, "b")):
        ax.text(0.03, 0.97, f"({tag})", transform=ax.transAxes, ha="left", va="top")
    handles = [Line2D([], [], ls="none", marker="D", color=C["neutral"], ms=5),
               Line2D([], [], ls="none", marker="o", color=C["grey_accent"], mfc="white", ms=5),
               Line2D([], [], ls="none", marker="o", color=C["primary"], mfc="white", ms=5),
               Line2D([], [], ls="none", marker="^", color=C["neutral"], ms=5),
               Line2D([], [], ls="-", marker="s", color=C["grey_accent"], ms=5, lw=1.5),
               Line2D([], [], ls="-", marker="s", color=C["primary"], ms=5, lw=1.5),
               Line2D([], [], ls="none", marker="s", color=C["neutral"], ms=5),
               Line2D([], [], ls="none", marker="s", color=C["neutral"], mfc="white", ms=5)]
    labels = ["Design, no board", "Two-layer, design's front end", "7628 cut out, design's front end",
              "$G_m$ raised alone ($R_E$ lowered)", "Two-layer, front end scaled, tail raised",
              "7628 cut out, front end scaled, tail raised", "(a) third harmonic with the VAS's sign",
              "(a) third harmonic with the capacitance's sign"]
    fig.legend(handles, labels, loc="outside lower center", ncol=2, frameon=False, handlelength=1.8,
               columnspacing=1.2)
    if len(sys.argv) > 1:
        out.mkdir(parents=True, exist_ok=True)
        fig.savefig(out / "board_compensation.png", dpi=300)
        fig.savefig(out / "board_compensation.pdf")
        plt.close(fig)
        print("written", out / "board_compensation.png")
    else:
        MF.export(fig, "fig25_board_compensation")
        print("fig25 done")


if __name__ == "__main__":
    main()
