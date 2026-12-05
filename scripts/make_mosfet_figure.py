"""Figures 55 and 56 of Section 6.2.  Figure 55 (main): design A's simulated loop gain with the bipolar output pair
(MJE15034/MJE15035) and with the two MOSFET pairs (FQP3P50 with FDP5N50NZ, and with FQP5N50C),
without load (solid) and with 10 nF behind the 47 ohm series resistor (dashed), from the saved
Middlebrook runs of mosfet_output_stage.py ('loop').  The dots mark each crossover (first sweep
point below 0 dB), and the horizontal line a 50 deg phase margin.  Reference lines are drawn thinner
than the 1.5 pt data curves.

Usage: python make_mosfet_figure.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

from make_figures import COLORS, DASH, ROOT, export, style


def curves():
    d = json.loads((ROOT / "sim" / "results" / "mosfet_output_stage.json").read_text(encoding="utf-8"))
    out = {}
    for pair in ("bjt", "fdp", "fqp"):
        for load, key in (("0", "0pF"), ("10n", "10000pF")):
            c = d[f"A_{pair}"]["loop_curves"][key]
            out[(pair, load)] = (np.array(c["f"]), np.array(c["mag_t"]), np.array(c["ph_t"]))
    return out


def main():
    style()
    data = curves()
    colors = {"bjt": COLORS["primary"], "fdp": COLORS["warm_accent"], "fqp": COLORS["cool_accent"]}
    fig, (am, ap) = plt.subplots(2, 1, figsize=(4.2, 4.9), sharex=True, constrained_layout=True)
    for (pair, load), (f, mag, ph) in data.items():
        m = f >= 1e4
        f, mag, ph = f[m], mag[m], ph[m]
        ls = "-" if load == "0" else DASH
        am.semilogx(f, 20 * np.log10(mag), color=colors[pair], linewidth=1.5, linestyle=ls)
        ap.semilogx(f, ph, color=colors[pair], linewidth=1.5, linestyle=ls)
        k = int(np.nonzero(mag < 1)[0][0])
        ap.plot(f[k], ph[k], marker="o", markersize=4, color=colors[pair], linestyle="none")
    am.axhline(0, color=COLORS["annotation"], linewidth=0.8)
    ap.axhline(-130, color=COLORS["annotation"], linewidth=0.8)
    ap.text(1.3e4, -126, "50° margin", ha="left", va="bottom", color=COLORS["annotation"])
    handles = [Line2D([], [], color=colors[p], linewidth=1.5, label=lab)
               for p, lab in (("bjt", "MJE15034/MJE15035"), ("fdp", "FQP3P50 with FDP5N50NZ"),
                              ("fqp", "FQP3P50 with FQP5N50C"))]
    handles += [Line2D([], [], color=COLORS["neutral"], linewidth=1.5, label="no load"),
                Line2D([], [], color=COLORS["neutral"], linewidth=1.5, linestyle=DASH, label="10 nF")]
    am.legend(handles=handles, loc="lower left")
    am.set_ylabel("Loop gain $|T|$ (dB)")
    ap.set_ylabel("Phase of $T$ (degrees)")
    ap.set_xlabel("Frequency (Hz)")
    am.set_xlim(1e4, 3e8)
    am.set_ylim(-45, 60)
    ap.set_ylim(-200, -60)
    ap.set_yticks([-180, -135, -90])
    export(fig, "fig12_mosfet_loop_gain")
    print("figure written")


def edge_figure():
    """Figure 56: the rising edge of design A's +-100 V step into 300 pF with the bipolar pair and
    with the FDP5N50NZ pair at R_O = 1 ohm and 0.82 ohm ('edge' runs of mosfet_output_stage.py):
    (a) the voltage across the load, (b) the current limiter QL1's collector current, which it takes
    from the high-impedance node.  Time is measured from the input edge."""
    runs = ROOT / "sim" / "runs" / "mosfet_output_stage"
    cases = (("bjt", "MJE15034/MJE15035, $R_O$ = 1 Ω", COLORS["primary"], "-"),
             ("fdp", "FQP3P50 with FDP5N50NZ, $R_O$ = 1 Ω", COLORS["warm_accent"], "-"),
             ("fdp_ro0.82", "FQP3P50 with FDP5N50NZ, $R_O$ = 0.82 Ω", COLORS["warm_accent"], DASH))
    fig, (av, ai) = plt.subplots(2, 1, figsize=(4.2, 4.9), sharex=True, constrained_layout=True)
    for label, text, color, ls in cases:
        d = np.loadtxt(runs / f"A_{label}_edge" / "edge.txt", skiprows=1)
        t = (d[:, 0] - 200e-9) * 1e9
        m = (t >= -20) & (t <= 200)
        av.plot(t[m], d[m, 1], color=color, linestyle=ls, linewidth=1.5, label=text)
        ai.plot(t[m], d[m, 4] * 1e3, color=color, linestyle=ls, linewidth=1.5)
    av.set_ylabel("Voltage across 300 pF (V)")
    av.set_ylim(-110, 110)
    av.legend(loc="lower right")
    ai.set_ylabel("Limiter current (mA)")
    ai.set_xlabel("Time after the input edge (ns)")
    ai.set_xlim(-20, 200)
    export(fig, "fig13_mosfet_limiter_edge")
    print("figure written")


if __name__ == "__main__":
    main()
    edge_figure()
