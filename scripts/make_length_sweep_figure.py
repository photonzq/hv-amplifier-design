"""The SPICE check of Figure 43b along 2 MHz, from sim/results/cable_length_sweep.json (run cable_length_sweep.py
first) and the prediction of Eqs. (100), (101) and (103) with the simulated Z_o (sim/results/cable_stability_curves.json):

fig31_length_sweep
  (a) the current in R_S at full power, 2 MHz, into 300 pF at the end of RG-58, against the cable's length: the
      linear current that 100 V needs (line) and the simulated peak current (markers); shaded: the lengths at which
      the linear current exceeds I_lim = 0.9 A, the band of Figure 43b at 2 MHz; dotted: where it exceeds 0.7 A.
  (b) the amplitude across the load: linear, 100 V times |V_L/V_th| (line), and simulated (markers).
  (c) the simulated THD across the load.

Prints the predicted crossings and a table of the simulated values against the prediction.

Usage: python make_length_sweep_figure.py
"""
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter

import cable_options as CO
import hvamp_sim as H
import make_figures as MF

sys.stdout.reconfigure(encoding="utf-8")
C = MF.COLORS
RS, CL, F0, V0, I_LIM = 47.0, 300e-12, 2e6, 100.0, 0.9
Z0, CP = CO.CABLES["RG-58"]
VEL = 1 / (Z0 * CP * 1e-12)


def main():
    MF.style()
    cur = json.loads((H.RESULTS / "cable_stability_curves.json").read_text(encoding="utf-8"))
    fz = np.array(cur["zout"]["f"])
    zo_c = np.array(cur["zout"]["re"]) + 1j * np.array(cur["zout"]["im"])
    zo = complex(np.interp(F0, fz, zo_c.real) + 1j * np.interp(F0, fz, zo_c.imag))
    zs = RS + zo
    w = 2 * np.pi * F0
    thl = np.arctan(w * CL * Z0)

    def predict(length):
        th = w * np.asarray(length) / VEL
        big = th + thl
        zc = -1j * Z0 / np.tan(big)
        i_lin = V0 / np.abs(zs + zc)
        vl = V0 * np.abs(-1j * Z0 * np.cos(thl) / (zs * np.sin(big) - 1j * Z0 * np.cos(big)))
        return i_lin, vl

    sw = json.loads((H.RESULTS / "cable_length_sweep.json").read_text(encoding="utf-8"))
    rows = sorted(sw.values(), key=lambda r: r["length_m"])
    ls = np.array([r["length_m"] for r in rows])
    ipk = np.array([r["i_rs_peak_A"] for r in rows])
    vamp = np.array([r["load_amp_V"] for r in rows])
    thd = np.array([r["thd_pct"] for r in rows])
    ln = np.linspace(0.0, 50.0, 5001)
    i_lin, vl_lin = predict(ln)
    over = ln[i_lin > I_LIM]
    a_on, a_off = float(over.min()), float(over.max())
    over7 = ln[i_lin > 0.7]
    b_on, b_off = float(over7.min()), float(over7.max())

    fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.55), constrained_layout=True)
    a, b, c = axs
    for ax in axs:
        ax.axvspan(a_on, a_off, color=C["warm_accent"], alpha=0.12, lw=0)
        for xv in (b_on, b_off):
            ax.axvline(xv, color=C["annotation"], lw=0.8, ls=":")
        ax.set_xlim(0, 50)
        ax.set_xlabel("Length of RG-58 (m)")
    a.plot(ln, i_lin, color=C["primary"], lw=1.5, label="linear, Eq. (103)")
    a.plot(ls, ipk, "o", color=C["warm_accent"], ms=4, mfc="white", mew=1.2, label="SPICE, peak")
    a.axhline(I_LIM, color=C["text"], lw=1.0, ls=MF.DASH)
    a.text(49, I_LIM + 0.04, "0.9 A", ha="right", va="bottom", color=C["text"])
    a.axhline(0.7, color=C["annotation"], lw=0.8, ls=":")
    a.text(9, 0.66, "0.7 A", ha="left", va="top", color=C["annotation"])
    a.set_ylim(0, 2.3)
    a.set_ylabel(r"Current in $R_S$ (A)")
    a.legend(loc="lower left", bbox_to_anchor=(0.08, 0.0), frameon=False, handlelength=1.4)
    b.plot(ln, vl_lin, color=C["primary"], lw=1.5, label="linear, Eq. (101)")
    b.plot(ls, vamp, "o", color=C["warm_accent"], ms=4, mfc="white", mew=1.2, label="SPICE")
    b.set_ylim(0, 160)
    b.set_ylabel("Amplitude at the load (V)")
    b.legend(loc="upper right", frameon=False, handlelength=1.4)
    c.semilogy(ls, thd, "o-", color=C["warm_accent"], ms=4, mfc="white", mew=1.2, lw=0.8)
    c.axhline(1.0, color=C["text"], lw=0.8, ls=MF.DASH)
    c.set_ylim(0.2, 100)
    c.yaxis.set_major_locator(FixedLocator([0.3, 1, 3, 10, 30, 100]))
    c.yaxis.set_major_formatter(FixedFormatter(["0.3", "1", "3", "10", "30", "100"]))
    c.yaxis.set_minor_formatter(NullFormatter())
    c.set_ylabel("THD at the load (%)")
    for ax, tag in zip(axs, "abc"):
        ax.text(0.10, 0.97, f"({tag})", transform=ax.transAxes, ha="left", va="top")
    MF.export(fig, "fig31_length_sweep")
    print("fig31 done")

    print(f"Z_o(2 MHz) = {zo:.3f} ohm; theta_L = {thl:.4f} rad; v = {VEL:.4g} m/s")
    print(f"predicted: linear current above 0.9 A from {a_on:.2f} m to {a_off:.2f} m")
    for lev in (0.7, 0.8):
        o = ln[i_lin > lev]
        print(f"           above {lev} A from {o.min():.2f} m to {o.max():.2f} m")
    ip, vp = predict(ls)
    print("length | linear I | SPICE peak | SPICE fundamental | linear V_L | SPICE V_L | THD | outi fundamental | NPN")
    for r, il, vv in zip(rows, ip, vp):
        print(f"{r['length_m']:6.1f} | {il:6.3f} A | {r['i_rs_peak_A']:6.3f} A | {r['i_fund_A']:6.3f} A | {vv:6.1f} V | "
              f"{r['load_amp_V']:6.1f} V | {r['thd_pct']:6.2f} % | {r['outi_amp_V']:6.1f} V | {r['p_npn_W']:5.1f} W")


if __name__ == "__main__":
    main()
