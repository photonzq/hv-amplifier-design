"""Section 5.13, Figures 31 and 32: the simulated delayed fold-back limit (foldback_sim.py) and its loop
(foldback_loop.py).

fig42_foldback_faults  the NPN output transistor's current after a fault, on a logarithmic time axis:
                       (a) a short behind 47 ohm with a 100 V command, (b) the same behind 10 ohm, (c) a full-scale
                       step from -100 V to +100 V into 1 uF behind 47 ohm; each for design A without the fold, with
                       the fold as first simulated, and with the full network (RZ = 10 ohm in series with each CF, a diode in
                       each fold transistor's collector and 220 pF across each current limiter's base resistor).  The
                       bands span the minimum to the maximum in each time bin, so ringing shows as a band; the lines
                       are each bin's time average (foldback_sim.logbins).
fig43_foldback_loop    the loop that QF1 closes while it limits, measured at its base (foldback_loop.py): (a) the phase
                       margin and (b) the crossover frequency against RZ, for shorts with commands of 10, 50 and
                       100 V and for the load held at -90 V with a 100 V command, behind 47 ohm and 10 ohm.

Usage: python make_foldback_figures.py
"""
import json
import re

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

import hvamp_sim as H
import make_figures as MF

CURVES = H.RESULTS / "foldback_sim_curves.json"
LOOP = H.RESULTS / "foldback_loop.json"


def us_ticks(ax):
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))


def fig_faults(cur):
    C = MF.COLORS
    fig = plt.figure(figsize=(6.5, 2.6), constrained_layout=True)
    gs = fig.add_gridspec(2, 3, height_ratios=[2.3, 0.12])
    axes = [fig.add_subplot(gs[0, k]) for k in range(3)]
    lax = fig.add_subplot(gs[1, :])
    lax.axis("off")
    panels = (("(a) Short, 47 Ω", ("A", "A_fold", "A_foldzdl"), "100V"),
              ("(b) Short, 10 Ω", ("A10", "A10_fold", "A10_foldzdl"), "100V"),
              ("(c) Step into 1 µF, 47 Ω", ("A", "A_fold", "A_foldzdl"), "bigstep_1uF"))
    styles = ((C["neutral"], "Design A, no fold"), (C["warm_accent"], "Fold as first simulated"),
              (C["primary"], "Full network (Figure 29)"))
    handles = []
    for ax, (title, keys, run) in zip(axes, panels):
        for key, (col, lab) in zip(keys, styles):
            c = cur[key][run]
            t = np.array(c["t"]) * 1e6
            ax.fill_between(t, c["min"], c["max"], color=col, alpha=0.25, lw=0)
            h, = ax.semilogx(t, c["mean"], color=col, lw=1.5, label=lab)
            if ax is axes[0]:
                handles.append(h)
        ax.set_xlim(0.01, t[-1])
        ax.set_ylim(-0.1, 1.35)
        us_ticks(ax)
        ax.set_xlabel("Time after the fault (µs)")
        ax.set_title(title, loc="left", fontsize=MF.FONT_SIZE)
    axes[0].set_ylabel("NPN output transistor's current (A)")
    lax.legend(handles, [h.get_label() for h in handles], loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=3,
               borderaxespad=0.0, borderpad=0.0, handlelength=2.0)
    MF.export(fig, "fig42_foldback_faults")


def fig_loop(loop):
    """Phase margin and crossover of the fold loop against RZ, for each fault state behind 47 ohm and 10 ohm."""
    C = MF.COLORS
    fig = plt.figure(figsize=(6.5, 2.9), constrained_layout=True)
    gs = fig.add_gridspec(1, 3, width_ratios=[2.4, 2.4, 1.7])
    ap, af, lax = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[0, 2])
    lax.axis("off")
    states = (("short10V", C["cool_accent"], "Short, 10 V command"), ("short50V", C["purple_accent"], "Short, 50 V command"),
              ("short100V", C["primary"], "Short, 100 V command"),
              ("hold-90V", C["warm_accent"], "Load held at −90 V, 100 V command"))
    # the RZ sweep of the fold loop as first simulated (keys without the _dq or _clead suffixes; limiter keys start L)
    sweep = {k: v for k, v in loop["summary"].items() if re.fullmatch(r"R(47|10)_[^_]+_rz[0-9.]+", k)}
    rzs = sorted({s["rz_ohm"] for s in sweep.values()})
    handles = []
    for point, col, lab in states:
        for design, ls, mk in (("47", "-", "o"), ("10", MF.DASH, "s")):
            rows = [loop["summary"][f"R{design}_{point}_rz{rz:g}"] for rz in rzs]
            pm = [r.get("pm_deg", np.nan) for r in rows]
            fc = [r.get("f_c_MHz", np.nan) for r in rows]
            h, = ap.plot(rzs, pm, color=col, ls=ls, lw=1.5, marker=mk, ms=3.5, label=f"{lab}, {design} Ω")
            af.semilogy(rzs, fc, color=col, ls=ls, lw=1.5, marker=mk, ms=3.5)
            handles.append(h)
    ap.axhline(0, color=C["annotation"], lw=0.8)
    for ax in (ap, af):
        ax.set_xlim(-0.5, 22.5)
        ax.set_xlabel("$R_Z$ in series with CF (Ω)")
    ap.set_ylabel("Phase margin of the fold loop (°)")
    ap.set_ylim(-30, 130)
    af.set_ylabel("Crossover frequency (MHz)")
    af.set_ylim(0.03, 20)
    af.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
    ap.set_title("(a)", loc="left", fontsize=MF.FONT_SIZE)
    af.set_title("(b)", loc="left", fontsize=MF.FONT_SIZE)
    lax.legend(handles, [h.get_label() for h in handles], loc="upper left", bbox_to_anchor=(0.0, 1.0),
               borderaxespad=0.0, borderpad=0.0, handlelength=2.6)
    MF.export(fig, "fig43_foldback_loop")


def main():
    MF.style()
    fig_faults(json.loads(CURVES.read_text(encoding="utf-8")))
    fig_loop(json.loads(LOOP.read_text(encoding="utf-8")))
    print("fig42 and fig43 done")


if __name__ == "__main__":
    main()
