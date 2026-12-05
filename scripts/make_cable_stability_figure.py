"""Where an unterminated cable is safe and where it is not, from sim/results/cable_stability.json and
_curves.json (run cable_stability.py first) and the telegrapher's equation:

fig28_cable_impedance_map
  (a) the impedance plane of Z_c, the cable's input impedance seen behind R_S.  Passive cables and
      loads fill the right half-plane, lossless ones with a capacitive load its imaginary axis.  The
      curve in the left half-plane is -(R_S + Z_o(f)), the only load at each frequency that would make
      the amplifier oscillate (Z_o from SPICE); the shaded discs are the loads that need more than
      I_lim = 0.9 A at the full-power envelope, |Z_o + R_S + Z_c| < V(f)/I_lim with
      V(f) = min(100 V, SR/(2 pi f)), SR = 2250 V/us, at 2, 5 and 10 MHz.  Markers: 300 pF alone,
      and 300 pF behind 5 m and 21.8 m of RG-58, at 2 MHz.
  (b) cable length against frequency for RG-58, RG-62 and RG-114 with 300 pF: the contour where the
      full-power envelope needs I_lim (inside: overload), from Z_c = -j Z0 cot(omega l/v + arctan(omega C_L Z0)).
  (c) Re Z_o + R_S and the parts of Z_o against frequency: the criterion Re Z_o + R_S > 0.
  (d) SPICE: the current in R_S over the last periods of the full-power 2 MHz sine into 300 pF behind
      1 m and 21.8 m of RG-58, against the limiter's 0.9-1.2 A.

Style and export as in make_figures.py; with a folder as the argument, cable_impedance_map.png there.

Usage: python make_cable_stability_figure.py [output folder]
"""
import json
import math
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle
from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter

import cable_options as CO
import hvamp_sim as H
import make_figures as MF

C = MF.COLORS
RS, CL, SR, I_LIM = 47.0, 300e-12, 2250e6, 0.9


def v_env(f):
    return np.minimum(100.0, SR / (2 * np.pi * f))


def z_cable(name, length, f, cl=CL):
    z0, cp = CO.CABLES[name]
    v = 1 / (z0 * cp * 1e-12)
    th = 2 * np.pi * f * length / v
    thl = np.arctan(2 * np.pi * f * cl * z0)
    return -1j * z0 / np.tan(th + thl)


def main():
    MF.style()
    res = json.loads((H.RESULTS / "cable_stability.json").read_text(encoding="utf-8"))
    cur = json.loads((H.RESULTS / "cable_stability_curves.json").read_text(encoding="utf-8"))
    fz = np.array(cur["zout"]["f"])
    zo = np.array(cur["zout"]["re"]) + 1j * np.array(cur["zout"]["im"])

    def zo_at(f):
        return np.interp(f, fz, zo.real) + 1j * np.interp(f, fz, zo.imag)

    fig = plt.figure(figsize=(6.5, 7.4), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1.15, 1.0])
    a = fig.add_subplot(gs[0, 0])
    b = fig.add_subplot(gs[0, 1])
    c = fig.add_subplot(gs[1, 0])
    d = fig.add_subplot(gs[1, 1])
    axs = [a, b, c, d]
    # (a) impedance plane
    a.add_patch(Rectangle((-200, -400), 200, 800, color="#E6E6E6", lw=0, zorder=0))
    cols = {2e6: C["warm_accent"], 5e6: C["brown_accent"], 10e6: C["purple_accent"]}
    clip = Rectangle((0, -400), 400, 800, transform=a.transData)
    for f, col in cols.items():
        cen = -(RS + zo_at(f))
        r = v_env(f) / I_LIM
        disc = Circle((cen.real, cen.imag), r, color=col, alpha=0.22, lw=0)
        a.add_patch(disc)
        disc.set_clip_path(clip)
        a.add_patch(Circle((cen.real, cen.imag), r, fill=False, color=col, lw=1.0, ls=(0, (5, 2))))
        a.text(cen.real, cen.imag + r + 4, f"{f/1e6:g} MHz, {float(v_env(f)):.0f} V", color=col, ha="center", va="bottom")
    m = (fz >= 1e4) & (fz <= 1e9)
    crit = -(RS + zo[m])
    a.plot(crit.real, crit.imag, color=C["primary"], lw=1.5)
    kmin = int(np.argmax(crit.real))
    a.annotate(f"$-(R_S + Z_o)$, closest\nat {fz[m][kmin]/1e6:.1f} MHz", xy=(crit.real[kmin], crit.imag[kmin]),
               xytext=(-125, -128), color=C["primary"], ha="left", va="top",
               arrowprops=dict(arrowstyle="-", color=C["primary"], lw=0.8))
    a.axvline(0, color=C["text"], lw=1.2)
    for lab, z, mk, dy in (("RG-58 5 m", z_cable("RG-58", 5.0, 2e6), "^", 0),
                           ("RG-58 21.8 m", z_cable("RG-58", 21.8, 2e6), "D", 0)):
        a.plot(z.real + 1.5, z.imag, mk, color=C["neutral"], ms=5, mfc="white", zorder=5)
        a.text(z.real + 9, z.imag + dy, lab + ", 2 MHz", ha="left", va="center")
    z300 = 1 / (1j * 2 * np.pi * 2e6 * CL)
    a.annotate(f"300 pF alone, 2 MHz: {z300.imag:.0f}j Ω", xy=(1.5, -198), xytext=(12, -170), ha="left", va="center",
               arrowprops=dict(arrowstyle="->", color=C["neutral"], lw=0.8))
    a.set_xlim(-130, 200)
    a.set_ylim(-200, 200)
    a.set_aspect("equal")
    a.set_xlabel(r"Re $Z_c$ ($\Omega$)")
    a.set_ylabel(r"Im $Z_c$ ($\Omega$)")
    a.text(-125, 190, "not passive", ha="left", va="top", color=C["annotation"])
    a.text(8, 190, "lossless cable\n+ capacitor", ha="left", va="top", color=C["text"])
    # (b) overload map: length against frequency
    f = np.logspace(np.log10(2e5), np.log10(2e7), 400)
    ln = np.logspace(-1, np.log10(50), 400)
    F, Lg = np.meshgrid(f, ln)
    zof = zo_at(F)
    for name, col in (("RG-58", C["primary"]), ("RG-62", C["purple_accent"]), ("RG-114", C["warm_accent"])):
        zc = z_cable(name, Lg, F)
        i_need = v_env(F) / np.abs(zof + RS + zc)
        cs = b.contour(F / 1e6, Lg, i_need, levels=[I_LIM], colors=[col], linewidths=1.5)
        if name == "RG-58":
            b.contourf(F / 1e6, Lg, i_need, levels=[I_LIM, 1e9], colors=[col], alpha=0.15)
        b.plot([], [], color=col, lw=1.5, label=f"{name}, {CO.CABLES[name][0]:g} Ω")
    b.set_xscale("log")
    b.set_yscale("log")
    b.set_ylim(0.3, 50)
    b.xaxis.set_major_locator(FixedLocator([0.2, 0.5, 1, 2, 5, 10, 20]))
    b.xaxis.set_major_formatter(FixedFormatter(["0.2", "0.5", "1", "2", "5", "10", "20"]))
    b.xaxis.set_minor_formatter(NullFormatter())
    b.yaxis.set_major_locator(FixedLocator([0.3, 1, 3, 10, 30]))
    b.yaxis.set_major_formatter(FixedFormatter(["0.3", "1", "3", "10", "30"]))
    b.yaxis.set_minor_formatter(NullFormatter())
    b.annotate("overload at full power\ninside each contour", xy=(1.7, 6.0), xytext=(0.22, 1.6), ha="left", va="center",
               color=C["text"], arrowprops=dict(arrowstyle="->", color=C["text"], lw=0.8))
    b.set_xlabel("Frequency (MHz)")
    b.set_ylabel("Cable length (m)")
    b.legend(loc="lower left", frameon=False)
    # (c) the criterion
    c.semilogx(fz / 1e6, zo.real + RS, color=C["primary"], lw=1.5, label=r"Re $Z_o$ + $R_S$")
    c.semilogx(fz / 1e6, zo.real, color=C["teal_accent"], lw=1.5, ls=(0, (5, 2)), label=r"Re $Z_o$")
    c.semilogx(fz / 1e6, zo.imag, color=C["brown_accent"], lw=1.5, ls=":", label=r"Im $Z_o$")
    c.axhline(0, color=C["text"], lw=0.8)
    c.set_xlim(0.01, 1000)
    c.set_ylim(-20, 80)
    c.xaxis.set_major_locator(FixedLocator([0.01, 0.1, 1, 10, 100, 1000]))
    c.xaxis.set_major_formatter(FixedFormatter(["0.01", "0.1", "1", "10", "100", "1000"]))
    c.xaxis.set_minor_formatter(NullFormatter())
    c.set_xlabel("Frequency (MHz)")
    c.set_ylabel(r"Impedance at outi ($\Omega$)")
    c.legend(loc="center left", frameon=False)
    # (d) SPICE: current in R_S at full power, 2 MHz
    for key, col in (("RG-58 1 m", C["neutral"]), ("RG-58 21.8 m", C["warm_accent"])):
        cc = cur["sine"][key]
        t = np.array(cc["t"])
        t = (t - t[0]) * 1e6
        d.plot(t, np.array(cc["i_rs"]), color=col, lw=1.5, label=key)
    d.axhspan(0.9, 1.2, color=C["highlight"], alpha=0.24, lw=0)
    d.axhspan(-1.2, -0.9, color=C["highlight"], alpha=0.24, lw=0)
    d.text(1.95, 1.05, "limiter, 0.9–1.2 A", ha="right", va="center", color=C["annotation"])
    d.set_xlim(0, 2.0)
    d.set_ylim(-1.9, 1.6)
    d.set_xlabel("Time (µs)")
    d.set_ylabel(r"Current in $R_S$ (A)")
    d.legend(loc="lower center", ncol=2, frameon=False)
    for ax, tag in zip(axs, "abcd"):
        pos = (0.97, 0.97, "right") if tag in "ac" else (0.03, 0.97, "left")
        ax.text(pos[0], pos[1], f"({tag})", transform=ax.transAxes, ha=pos[2], va="top")
    if len(sys.argv) > 1:
        out = Path(sys.argv[1])
        fig.savefig(out / "cable_impedance_map.png", dpi=300)
        fig.savefig(out / "cable_impedance_map.pdf")
        plt.close(fig)
        print("written", out / "cable_impedance_map.png")
    else:
        MF.export(fig, "fig28_cable_impedance_map")
        print("fig28 done")
    # numbers for the text
    for name in ("RG-58", "RG-62", "RG-114"):
        z0, cp = CO.CABLES[name]
        lens = np.linspace(0.1, 60, 6000)
        i2 = 100.0 / np.abs(zo_at(2e6) + RS + z_cable(name, lens, 2e6))
        over = lens[i2 > I_LIM]
        runs = []
        if over.size:
            start = over[0]
            for k in range(1, over.size):
                if over[k] - over[k - 1] > 0.02:
                    runs.append((start, over[k - 1]))
                    start = over[k]
            runs.append((start, over[-1]))
        print(f"{name}: at 2 MHz and 100 V, I > {I_LIM} A for lengths " + ", ".join(f"{p:.1f}-{q:.1f} m" for p, q in runs[:3]))
        for length in (5.0,):
            ff = np.logspace(5, 8, 20000)
            zc = z_cable(name, length, ff)
            # the first input short: the first crossing of X from capacitive (negative) to inductive
            k = int(np.nonzero((zc.imag[:-1] < 0) & (zc.imag[1:] >= 0))[0][0])
            thl = math.atan(2 * math.pi * ff[k] * CL * z0)
            print(f"   {length:g} m: first input short at {ff[k]/1e6:.2f} MHz; load peak (Z0/R_S) cos(theta_L) = "
                  f"{z0/RS*math.cos(thl):.2f} ({20*math.log10(z0/RS*math.cos(thl)):+.1f} dB); full-power envelope there "
                  f"{float(v_env(ff[k])):.0f} V -> {float(v_env(ff[k]))/RS:.2f} A")


if __name__ == "__main__":
    main()
