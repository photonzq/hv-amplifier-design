"""Figures 22-24 of Section 5.10 (files fig9, fig10 and fig11).

fig9_node_capacitance_vs_voltage: the high-impedance node's capacitance against the output
voltage, from the junction law C = CJC/(1 + V_CB/VJC)^MJC with the model cards' parameters, split
into the compensation capacitors (fixed), the VAS cascodes Q11/Q12 and the drivers Q13/Q14.  The
cascode bases sit 6 V inside the +-120 V rails (designs A and C2), the drivers' collectors on the
rails, and bp and bn sit 1.33 V above and below the output.

fig10_distortion_trace: THD at 2 MHz into 300 pF for the cases of distortion_trace.py.

Usage: python make_distortion_figures.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np

from make_figures import COLORS, DASH, ROOT, export, style

CARDS = {"KSA1381": (11.7e-12, 0.541, 0.329), "KSC3503": (8.2e-12, 0.75, 0.31)}


def cj(part, v):
    c0, vj, m = CARDS[part]
    return c0 / (1 + v / vj) ** m


def capacitance():
    v = np.linspace(-100, 100, 401)
    bp, bn = v + 1.33, v - 1.33
    casc = cj("KSA1381", (120 - 6) - bp) + cj("KSC3503", bn - (-120 + 6))
    drv = cj("KSC3503", 120 - bp) + cj("KSA1381", bn + 120)
    cc = np.full_like(v, 6e-12)
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    ax.plot(v, (cc + casc + drv) * 1e12, color=COLORS["neutral"], linewidth=1.5, label="node, total")
    ax.plot(v, casc * 1e12, color=COLORS["warm_accent"], linewidth=1.5, label="cascodes Q11 + Q12")
    ax.plot(v, drv * 1e12, color=COLORS["primary"], linewidth=1.5, label="drivers Q13 + Q14")
    ax.plot(v, cc * 1e12, color=COLORS["annotation"], linewidth=1.5, linestyle=DASH, label="CC1 + CC2")
    ax.set_xlabel("Output voltage (V)")
    ax.set_ylabel("Capacitance (pF)")
    ax.set_xlim(-100, 100)
    ax.set_ylim(0, 18)
    ax.legend(loc="upper center", ncol=2)
    export(fig, "fig9_node_capacitance_vs_voltage")
    i0, i1 = np.argmin(np.abs(v)), np.argmin(np.abs(v - 97))
    print(f"node capacitance: {(cc+casc+drv)[i0]*1e12:.2f} pF at 0 V, {(cc+casc+drv)[i1]*1e12:.2f} pF at +97 V; "
          f"cascodes {casc[i0]*1e12:.2f} -> {casc[i1]*1e12:.2f} pF, drivers {drv[i0]*1e12:.2f} -> {drv[i1]*1e12:.2f} pF; "
          f"at -97 V total {(cc+casc+drv)[np.argmin(np.abs(v+97))]*1e12:.2f} pF")


def trace():
    r = json.loads((ROOT / "sim" / "results" / "distortion_trace.json").read_text(encoding="utf-8"))
    rows = [("C1", "real", "C1 as designed"),
            ("C1", "ideal_mirror", "C1, ideal mirrors"),
            ("C1", "ideal_shift", "C1, ideal mirrors and level shifters"),
            ("C1", "split_A", "C1, class-A split into the cascodes"),
            ("C1", "split_B", "C1, class-B split into the cascodes"),
            ("C1", "ideal_all_nlc", "C1, no cascodes, their capacitance voltage-dependent"),
            ("C1", "ideal_all", "C1, no cascodes, their capacitance fixed"),
            ("C1", "output_ideal", "C1, idealised op amp, capacitance fixed"),
            ("C2", "linear_vas", "C2, VAS with 316 and 113 ohm"),
            ("C2", "csc_linear", "C2, cascode capacitance fixed"),
            ("C2", "csc_junction", "C2, cascode capacitance voltage-dependent"),
            ("C2", "real", "C2 as designed"),
            ("A", "real", "design A")]
    colors = {"C1": COLORS["warm_accent"], "C2": COLORS["cool_accent"], "A": COLORS["primary"]}
    fig, ax = plt.subplots(figsize=(6.5, 3.6), constrained_layout=True)
    y = np.arange(len(rows))[::-1]
    for yy, (d, key, label) in zip(y, rows):
        val = r[d][key]["thd_pct"]
        ax.barh(yy, val, color=colors[d], height=0.65)
        ax.text(val + 0.015, yy, f"{val:.2f} %", va="center", ha="left", color=COLORS["text"])
    ax.set_yticks(y)
    ax.set_yticklabels([row[2] for row in rows])
    ax.set_xlabel("THD at 2 MHz into 300 pF (%)")
    ax.set_xlim(0, 1.3)
    export(fig, "fig10_distortion_trace")


def mechanism():
    """fig11_distortion_mechanism: (a) the VAS's node current against its drive for design A's
    values and for the 316/113 ohm version, with the small-signal tangents; (b) the third-harmonic
    terms of the output over one period, from distortion_mechanism.py's amplitudes, with the
    ideal signs (the capacitance flattens the voltage peaks, the compressive VAS sharpens them)."""
    import distortion_mechanism as M
    r = json.loads((ROOT / "sim" / "results" / "distortion_mechanism.json").read_text(encoding="utf-8"))
    fig, (axa, axb) = plt.subplots(2, 1, figsize=(4.2, 5.6), constrained_layout=True)
    i_d = np.linspace(-4.6e-3, 4.6e-3, 93)
    for (rc, rev, i0, label, color) in ((100, 33, 9.36e-3, "100 Ω and 33 Ω (designs A, C2)", COLORS["cool_accent"]),
                                        (316, 113, 4.70e-3, "316 Ω and 113 Ω", COLORS["purple_accent"])):
        i_n = M.vas_node_current(i_d, rc, rev, i0)
        k0 = int(np.argmin(np.abs(i_d)))
        slope = (i_n[k0 + 1] - i_n[k0 - 1]) / (i_d[k0 + 1] - i_d[k0 - 1])
        axa.plot(i_d * 1e3, i_n * 1e3, color=color, linewidth=1.5, label=label)
        axa.plot(i_d * 1e3, slope * i_d * 1e3, color=color, linewidth=1.0, linestyle=DASH)
    axa.axvspan(-3.56, 3.56, color=COLORS["highlight"], alpha=0.24, linewidth=0, zorder=0)
    axa.set_xlabel("Change of the converter's current per side (mA)")
    axa.set_ylabel("Node current (mA)")
    axa.set_xlim(-4.6, 4.6)
    axa.legend(loc="upper left")
    axa.text(0.97, 0.06, "(a)", transform=axa.transAxes, ha="right", va="bottom")
    th = np.linspace(0, 2 * np.pi, 721)
    cap = r["terms"]["all"] * 100
    vas = r["terms"]["design A / C2, 100 and 33 ohm"] * 100
    axb.plot(np.degrees(th), np.sin(th), color=COLORS["annotation"], linewidth=1.0, linestyle=DASH,
             label="fundamental, scaled to 1 %")
    axb.plot(np.degrees(th), cap * np.sin(3 * th), color=COLORS["warm_accent"], linewidth=1.5,
             label=f"node capacitance, {cap:.2f} %")
    axb.plot(np.degrees(th), -vas * np.sin(3 * th), color=COLORS["cool_accent"], linewidth=1.5,
             label=f"VAS, {vas:.2f} %")
    axb.plot(np.degrees(th), (cap - vas) * np.sin(3 * th), color=COLORS["neutral"], linewidth=1.5,
             label=f"sum, {abs(cap - vas):.2f} %")
    axb.set_xlabel("Phase of the output (degrees)")
    axb.set_ylabel("Third harmonic (% of amplitude)")
    axb.set_xlim(0, 360)
    axb.set_xticks([0, 90, 180, 270, 360])
    axb.set_ylim(-1.6, 2.4)
    axb.legend(loc="upper center", ncol=2)
    axb.text(0.97, 0.06, "(b)", transform=axb.transAxes, ha="right", va="bottom")
    export(fig, "fig11_distortion_mechanism")


def main():
    style()
    capacitance()
    trace()
    mechanism()
    print("figures written")


if __name__ == "__main__":
    main()
