"""The step responses of every version, for the comparison at the end of Section 5:
(a) the single amplifiers into 300 pF (designs A, A2, B, C1, C2, and A and C2 with the
MOSFET pair of Section 6.2 and its 0.82-ohm source resistors); (b) the 1 nF versions (four
design-A1 modules, the bridges with two and four modules per side).  The input steps from
-2.5 V to +2.5 V (from -1.25 V to +1.25 V per bridge side) at 200 ns with 1 ns edges; the
plots show the voltage across the load against the time after the input edge.  Style and
export as in make_figures.py.

Usage: python make_step_figure.py
"""
import matplotlib.pyplot as plt
import numpy as np

import make_figures as MF

RUNS = MF.RUNS
C = MF.COLORS
SINGLE = [
    ("step/vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.742k_ilim1.0_mje15034/cl300p/step.txt", "Design A", C["primary"], "-"),
    ("step/vfa_A_fzt_n_drv2.0_rd100.0_mje15034/cl300p/step.txt", "Design A2", C["teal_accent"], "-"),
    ("step/cfa_rs47_ri135.0_rx3.3_rb12.827k_ilim1.0_rf1500.0_rg38.46_mje15034/cl300p/step.txt", "Design B",
     C["warm_accent"], "-"),
    ("step/opc1_mje15034/cl300p/step.txt", "Design C1", C["cool_accent"], "-"),
    ("step/opc2_mje15034/cl300p/step.txt", "Design C2", C["purple_accent"], "-"),
    ("step/vfa_mos_fdp_ro0.82_fqp3p50_fdp5n50nz/cl300p/step.txt", "Design A, MOSFET pair", C["primary"], MF.DASH),
    ("step/opc2_mos_fdp_ro0.82_fqp3p50_fdp5n50nz/cl300p/step.txt", "Design C2, MOSFET pair", C["purple_accent"],
     MF.DASH),
]
MULTI = [
    ("parallel/A1x4/step/cl1000p/step.txt", "Four modules, single-ended", C["primary"], "-", False),
    ("bridge/B2/step/cl1000p/step.txt", "Bridge, two modules per side", C["warm_accent"], "-", True),
    ("bridge/B4/step/cl1000p/step.txt", "Bridge, four modules per side", C["cool_accent"], "-", True),
]
T0 = 200e-9          # the input edge


def load(rel, bridge=False):
    d = np.loadtxt(RUNS / rel, skiprows=1, ndmin=2)
    v = d[:, 1] - d[:, 2] if bridge else d[:, 1]
    return (d[:, 0] - T0) * 1e9, v


def main():
    MF.style()
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(4.2, 4.6), sharex=True, constrained_layout=True)
    for rel, label, color, ls in SINGLE:
        t, v = load(rel)
        a1.plot(t, v, color=color, linestyle=ls, linewidth=1.5, label=label)
    for rel, label, color, ls, bridge in MULTI:
        t, v = load(rel, bridge)
        a2.plot(t, v, color=color, linestyle=ls, linewidth=1.5, label=label)
    for ax, tag, load_txt in ((a1, "(a)", "300 pF"), (a2, "(b)", "1 nF")):
        ax.set_xlim(-20, 400)
        ax.set_ylim(-110, 110)
        ax.set_ylabel(f"Voltage across {load_txt} (V)")
        ax.text(0.02, 0.95, tag, transform=ax.transAxes, va="top", ha="left")
        ax.legend(loc="lower right", handlelength=2.6)
    a2.set_xlabel("Time after the input edge (ns)")
    MF.export(fig, "fig15_step_all_versions")
    plt.close(fig)
    print("saved fig15_step_all_versions")


if __name__ == "__main__":
    main()
