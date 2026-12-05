"""Figures of Section 5.12, from saved results only (no simulation):

fig16_distortion_sweeps   THD of designs A, B and C2 (a) against frequency at the full +-100 V
                          input range and (b) against output amplitude at 2 MHz, into 300 pF
                          (solid) and without load (dashed); distortion_sweeps.json
fig17_h2_trace            (a) the second harmonic at 2 MHz against the load capacitance for design
                          A, with its PNP output transistor mirrored, and with the PNP driver also
                          mirrored (h2_trace.json); (b) the two output transistors' emitter
                          currents over one period into 300 pF, design A against the mirrored
                          output pair (the saved runs, through h2_waveforms.load)

Style and export as in make_figures.py.

Usage: python make_distortion_sweep_figures.py
"""
import json

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator, LogFormatterMathtext, NullFormatter

import h2_waveforms as W
import hvamp_sim as H
import make_figures as MF

C = MF.COLORS
DESIGN_STYLE = {"A": ("Design A", C["primary"]), "B": ("Design B", C["warm_accent"]),
                "C2": ("Design C2", C["purple_accent"])}


def sweeps():
    res = json.loads((H.RESULTS / "distortion_sweeps.json").read_text(encoding="utf-8"))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.0), constrained_layout=True, sharey=True)
    for key, (label, color) in DESIGN_STYLE.items():
        freq = res[key]["freq"]
        f = np.array([float(k.replace("MHz", "")) for k in freq])
        order = np.argsort(f)
        amps = res[key]["amp"]
        a = [float(k.replace("V", "")) * 40 for k in amps] + [100.0]
        a_order = np.argsort(a)
        for load, ls in (("300pF", "-"), ("0pF", MF.DASH)):
            thd_f = np.array([freq[k][load]["thd_pct"] for k in freq])
            a1.plot(f[order], thd_f[order], color=color, linestyle=ls, linewidth=1.5, marker="o", markersize=3,
                    label=f"{label}, {'300 pF' if load == '300pF' else 'no load'}")
            thd_a = np.array([amps[k][load]["thd_pct"] for k in amps] + [freq["2MHz"][load]["thd_pct"]])
            a2.plot(np.array(a)[a_order], thd_a[a_order], color=color, linestyle=ls, linewidth=1.5, marker="o",
                    markersize=3)
    a1.set_xscale("log")
    a1.set_yscale("log")
    a1.xaxis.set_major_locator(FixedLocator([0.1, 0.2, 0.5, 1, 2, 3]))
    a1.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:g}"))
    a1.xaxis.set_minor_formatter(NullFormatter())
    a1.yaxis.set_major_formatter(LogFormatterMathtext())
    a1.set_xlabel("Frequency (MHz)")
    a1.set_ylabel("THD (%)")
    a2.set_xlabel("Output amplitude at 2 MHz (V)")
    a2.set_xlim(0, 105)
    for ax, tag in ((a1, "(a)"), (a2, "(b)")):
        ax.text(0.03, 0.95, tag, transform=ax.transAxes, va="top", ha="left")
    a1.legend(loc="lower right", handlelength=2.6, fontsize=7)
    MF.export(fig, "fig16_distortion_sweeps")
    print("saved fig16_distortion_sweeps")


def h2_trace():
    res = json.loads((H.RESULTS / "h2_trace.json").read_text(encoding="utf-8"))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.5, 3.0), constrained_layout=True)
    for name, label, color in (("real", "Design A", C["primary"]),
                               ("sym_out", "PNP output transistor mirrored", C["cool_accent"]),
                               ("sym_drv", "PNP driver also mirrored", C["purple_accent"])):
        loads = res[name]["loads"]
        cl = [float(k.replace("pF", "")) for k in loads]
        h2 = [loads[k]["h2_dBc"] for k in loads]
        a1.plot(cl, h2, color=color, linewidth=1.5, marker="o", markersize=3, label=label)
    a1.set_xlabel("Load capacitance (pF)")
    a1.set_ylabel("Second harmonic at 2 MHz (dBc)")
    a1.set_xlim(-10, 410)
    a1.legend(loc="center right", fontsize=7)
    for name, ls, label in (("real", "-", "Design A"), ("sym_out", MF.DASH, "mirrored output pair")):
        t, vo, voi, i15, i16 = W.load(name)
        n = len(t)
        x1 = np.sum(vo * np.exp(-2j * np.pi * np.arange(n) / n)) * 2 / n
        phi = -np.degrees(np.angle(x1)) - 90.0
        ang = ((np.arange(n) / n * 360.0) - phi) % 360.0
        k = np.argsort(ang)
        a2.plot(ang[k], i15[k] * 1e3, color=C["primary"], linestyle=ls, linewidth=1.5, label=f"NPN, {label}")
        a2.plot(ang[k], i16[k] * 1e3, color=C["warm_accent"], linestyle=ls, linewidth=1.5, label=f"PNP, {label}")
    a2.set_xlim(0, 360)
    a2.xaxis.set_major_locator(FixedLocator([0, 90, 180, 270, 360]))
    a2.set_xlabel("Phase of the output voltage (degrees)")
    a2.set_ylabel("Emitter current (mA)")
    a2.legend(loc="upper center", fontsize=7, ncol=1)
    a2.set_ylim(-30, 520)
    for ax, tag in ((a1, "(a)"), (a2, "(b)")):
        ax.text(0.03, 0.95, tag, transform=ax.transAxes, va="top", ha="left")
    MF.export(fig, "fig17_h2_trace")
    print("saved fig17_h2_trace")


if __name__ == "__main__":
    MF.style()
    sweeps()
    h2_trace()
