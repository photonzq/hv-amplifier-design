"""Figures for the +-100 V amplifier prototypes, from the ngspice runs in sim/runs.
Style follows the shared plotting note (Arial 8 pt, 4.2 x 3.24 in, muted palette,
600-dpi PNG and PDF with editable text)."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "sim" / "runs"
FIG = ROOT / "figures"

FONT_SIZE = 8.0
COLORS = {"primary": "#385C9E", "neutral": "#4D4D4D", "warm_accent": "#9E403D", "cool_accent": "#477A57",
          "purple_accent": "#6B5B95", "teal_accent": "#3F7F82", "brown_accent": "#7D5C46",
          "grey_accent": "#6F6F6F", "highlight": "#EED671", "annotation": "#767676", "text": "#272727",
          "axes": "#000000", "background": "#FFFFFF"}
DASH = (0, (5, 2))

A_TAG = "vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.742k_ilim1.0_mje15034"
B_TAG = "cfa_rs47_ri135.0_rx3.3_rb12.827k_ilim1.0_rf1500.0_rg38.46_mje15034"


def style():
    plt.rcParams.update({
        "figure.facecolor": COLORS["background"], "axes.facecolor": COLORS["background"],
        "axes.edgecolor": COLORS["axes"], "axes.labelcolor": COLORS["text"], "text.color": COLORS["text"],
        "xtick.color": COLORS["axes"], "ytick.color": COLORS["axes"], "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans", "sans-serif"], "font.size": FONT_SIZE,
        "axes.labelsize": FONT_SIZE, "axes.titlesize": FONT_SIZE, "xtick.labelsize": FONT_SIZE,
        "ytick.labelsize": FONT_SIZE, "legend.fontsize": FONT_SIZE, "axes.linewidth": 0.8,
        "axes.spines.top": True, "axes.spines.right": True, "xtick.top": True, "ytick.right": True,
        "xtick.direction": "in", "ytick.direction": "in", "legend.frameon": False, "axes.grid": False,
        "text.usetex": False, "mathtext.fontset": "cm", "axes.formatter.use_mathtext": True,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.facecolor": "white", "savefig.bbox": "tight"})


def export(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=600)
    fig.savefig(FIG / f"{name}.pdf")
    plt.close(fig)


def load(path):
    return np.loadtxt(path, skiprows=1, ndmin=2)


def fig_ac():
    """Closed-loop gain at the load, normalised to its low-frequency value."""
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    cases = [("vfa_v2_ilim_mje15034", "cl0p", "Design A, no load", COLORS["primary"], "-"),
             ("vfa_v2_ilim_mje15034", "cl300p", "Design A, 300 pF", COLORS["primary"], DASH),
             ("cfa_v2_rf=1500_mje15034", "cl0p", "Design B, no load", COLORS["warm_accent"], "-"),
             ("cfa_v2_rf=1500_mje15034", "cl300p", "Design B, 300 pF", COLORS["warm_accent"], DASH)]
    for folder, cl, label, color, ls in cases:
        d = load(RUNS / "ac" / folder / cl / "ac.txt")
        f, h = d[:, 0], np.abs(d[:, 1] + 1j * d[:, 2])
        ax.semilogx(f, 20 * np.log10(h / h[0]), color=color, linestyle=ls, linewidth=1.5, label=label)
    f = np.logspace(3, np.log10(2e8), 400)
    rc = 1 / np.sqrt(1 + (2 * np.pi * f * 200 * 300e-12) ** 2)
    ax.semilogx(f, 20 * np.log10(rc), color=COLORS["neutral"], linestyle=":", linewidth=1.5,
                label="200 $\\Omega$ into 300 pF alone")
    ax.axvline(2e6, color=COLORS["annotation"], linewidth=0.8, linestyle=DASH, label="_nolegend_")
    ax.set_xlim(1e5, 1e8)
    ax.set_ylim(-12, 3)
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Gain relative to DC (dB)")
    ax.legend(loc="lower left")
    export(fig, "fig1_frequency_response")


def fig_step():
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    cases = [(A_TAG, "Design A", COLORS["primary"], "-"),
             (B_TAG, "Design B", COLORS["warm_accent"], "-"),
             ("vfa_v2_lt1028buf_mje15034", "Design A behind an LT1028-class buffer", COLORS["neutral"], DASH)]
    for folder, label, color, ls in cases:
        d = load(RUNS / "step" / folder / "cl300p" / "step.txt")
        t, v = d[:, 0], d[:, 1]
        m = (t > 0.1e-6) & (t < 1.2e-6)
        ax.plot((t[m] - 0.2e-6) * 1e9, v[m], color=color, linestyle=ls, linewidth=1.5, label=label)
    ax.set_xlabel("Time after the input step (ns)")
    ax.set_ylabel("Voltage across 300 pF (V)")
    ax.set_xlim(-100, 1000)
    ax.legend(loc="lower right")
    export(fig, "fig2_step_300pF")


def fig_sine():
    d = load(RUNS / "sine" / A_TAG / "cl300p_2MHz" / "sine.txt")
    t, vo, voi = d[:, 0], d[:, 1], d[:, 2]
    m = t > t[-1] - 1e-6
    i_out = (voi - vo) / 47.0
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    tt = (t[m] - t[m][0]) * 1e9
    ax.plot(tt, vo[m], color=COLORS["primary"], linewidth=1.5, label="Voltage across 300 pF")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Voltage across 300 pF (V)", color=COLORS["primary"])
    ax.set_ylim(-125, 175)
    ax2 = ax.twinx()
    ax2.plot(tt, i_out[m], color=COLORS["warm_accent"], linewidth=1.5, linestyle=DASH, label="Output current")
    ax2.set_ylabel("Output current (A)", color=COLORS["warm_accent"])
    ax2.set_ylim(-0.5, 0.7)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper center", ncol=2)
    export(fig, "fig3_sine_2MHz_300pF")


def fig_loop():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.2, 4.2), sharex=True, constrained_layout=True)
    for cl, label, color in (("cl0p", "no load", COLORS["primary"]), ("cl300p", "300 pF", COLORS["warm_accent"]),
                             ("cl10000p", "10 nF", COLORS["cool_accent"])):
        d = np.loadtxt(RUNS / "loop" / "vfa_v2_ilim_mje15034" / cl / "loop_gain.txt", skiprows=1)
        a1.semilogx(d[:, 0], 20 * np.log10(d[:, 1]), color=color, linewidth=1.5, label=f"Design A, {label}")
        a2.semilogx(d[:, 0], d[:, 2], color=color, linewidth=1.5)
    a1.axhline(0, color=COLORS["annotation"], linewidth=0.8, linestyle=DASH)
    a2.axhline(-180, color=COLORS["annotation"], linewidth=0.8, linestyle=DASH)
    a1.set_ylabel("Loop gain (dB)")
    a2.set_ylabel("Loop phase (degrees)")
    a2.set_xlabel("Frequency (Hz)")
    a1.set_xlim(1e4, 1e9)
    a1.set_ylim(-40, 65)
    a2.set_ylim(-300, 10)
    a1.legend(loc="lower left")
    export(fig, "fig4_loop_gain_designA")


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    style()
    fig_ac()
    fig_step()
    fig_sine()
    fig_loop()
    print("done")


def fig_parts():
    """Design A with the three sets of 300 V small-signal parts: step into 300 pF."""
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    cases = [(A_TAG, "Design A (KSC3503/KSA1381 class)", COLORS["primary"], "-"),
             ("vfa_A_fztin_kt_mje15034", "Design A1 (FZT input cascodes)", COLORS["warm_accent"], DASH),
             ("vfa_A_fzt_n_drv2.0_rd100.0_mje15034", "Design A2 (FZT throughout)", COLORS["cool_accent"], "-")]
    for folder, label, color, ls in cases:
        d = load(RUNS / "step" / folder / "cl300p" / "step.txt")
        t, v = d[:, 0], d[:, 1]
        m = (t > 0.1e-6) & (t < 0.7e-6)
        ax.plot((t[m] - 0.2e-6) * 1e9, v[m], color=color, linestyle=ls, linewidth=1.5, label=label)
    ax.set_xlabel("Time after the input step (ns)")
    ax.set_ylabel("Voltage across 300 pF (V)")
    ax.set_xlim(-50, 450)
    ax.legend(loc="lower right")
    export(fig, "fig5_parts_step_300pF")


if __name__ == "__main__" and "parts" in __import__("sys").argv:
    style()
    fig_parts()
    print("fig5 done")


def fig_x4():
    """Four design-A1 modules in parallel at 2 MHz into 1 nF, with the mismatch of Section 5.8:
    voltage across the load and the current of each module."""
    d = load(RUNS / "parallel" / "A1x4_mis" / "sine" / "cl1000p_2MHz" / "sine.txt")
    t, vo = d[:, 0], d[:, 1]
    m = t > t[-1] - 1e-6
    tt = (t[m] - t[m][0]) * 1e9
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    ax.plot(tt, vo[m], color=COLORS["neutral"], linewidth=1.5, label="Voltage across 1 nF")
    ax.set_xlabel("Time (ns)")
    ax.set_ylabel("Voltage across 1 nF (V)")
    ax.set_ylim(-125, 290)
    ax2 = ax.twinx()
    names = ["Module 1 (2.7 pF, +3 mV)", "Module 2 (3.3 pF, −3 mV)", "Modules 3 and 4 (nominal)"]
    cols = [COLORS["warm_accent"], COLORS["primary"], COLORS["cool_accent"]]
    for k, (name, c) in enumerate(zip(names, cols), 1):
        ik = (d[m, 1 + k] - vo[m]) / 47.0
        ax2.plot(tt, ik, color=c, linewidth=1.5, linestyle=DASH, label=name)
    ax2.set_ylabel("Module output current (A)")
    ax2.set_ylim(-0.45, 1.05)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", ncol=1)
    export(fig, "fig6_four_modules_1nF")


if __name__ == "__main__" and "x4" in __import__("sys").argv:
    style()
    fig_x4()
    print("fig6 done")


def soa_line():
    """MJE15034 DC safe operating area as read off its data sheet (Fig. 2, case at 25 C):
    4 A up to 12.5 V, the 50 W hyperbola to 1 A at 50 V, then the second-breakdown line to
    0.04 A at 210 V and 0.012 A at 350 V."""
    v1 = np.array([1.0, 12.5])
    v2 = np.logspace(np.log10(12.5), np.log10(50), 50)
    v3 = np.logspace(np.log10(50), np.log10(210), 50)
    v4 = np.logspace(np.log10(210), np.log10(350), 20)
    i3 = (v3 / 50) ** (np.log(0.04) / np.log(210 / 50))
    i4 = 0.04 * (v4 / 210) ** (np.log(0.012 / 0.04) / np.log(350 / 210))
    return np.concatenate([v1, v2, v3, v4]), np.concatenate([[4.0, 4.0], 50 / v2, i3, i4])


def fig_soa():
    """Operating trajectory of one NPN output transistor over a 2 MHz cycle into 1 nF, for the
    single-ended four-module amplifier and the two bridges, against the DC safe-operating line."""
    cases = [
        (RUNS / "parallel" / "A1x4" / "sine" / "cl1000p_2MHz" / "sine.txt", 120.0, 4, "outi1", "x1.o1",
         "Four modules, single-ended, ±120 V", COLORS["warm_accent"], "-"),
        (RUNS / "bridge" / "B2" / "sine" / "cl1000p_2MHz" / "sine.txt", 65.0, None, "outia1", "xa1.o1",
         "Bridge, two modules per side, ±65 V", COLORS["primary"], DASH),
        (RUNS / "bridge" / "B4" / "sine" / "cl1000p_2MHz" / "sine.txt", 65.0, None, "outia1", "xa1.o1",
         "Bridge, four modules per side, ±65 V", COLORS["cool_accent"], "-"),
    ]
    fig, ax = plt.subplots(figsize=(4.2, 3.24), constrained_layout=True)
    vs, isoa = soa_line()
    ax.loglog(vs, isoa, color=COLORS["neutral"], linewidth=1.5, label="MJE15034 DC limit (data sheet)")
    for path, vrail, _, outi, o1, label, color, ls in cases:
        names = open(path, encoding="utf-8").readline().split()
        d = load(path)
        t = d[:, 0]
        m = t > t[-1] - 0.5e-6
        col = {nm: d[:, k] for k, nm in enumerate(names)}
        vce = vrail - col[f"v({o1})"][m]
        ic = (col[f"v({o1})"][m] - col[f"v({outi})"][m]) / 1.0
        keep = ic > 1e-3
        ax.loglog(vce[keep], ic[keep], color=color, linestyle=ls, linewidth=1.5, label=label)
    ax.set_xlim(5, 400)
    ax.set_ylim(0.01, 60)
    ax.set_xlabel("Collector-emitter voltage (V)")
    ax.set_ylabel("Collector current (A)")
    ax.legend(loc="upper right")
    export(fig, "fig7_soa_trajectories_1nF")


if __name__ == "__main__" and "soa" in __import__("sys").argv:
    style()
    fig_soa()
    print("fig7 done")
