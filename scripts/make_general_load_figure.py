"""Loads that are not a pure capacitance and series terminations, for Section 5.18, from the telegrapher's
equation (reflection-coefficient form), design A's simulated closed-loop output impedance
(sim/results/cable_stability_curves.json, run cable_stability.py zout first) and the SPICE runs of
general_load_sim.py (sim/results/general_load_sim.json and _curves.json):

fig29_general_load
  (a) the reflection-coefficient plane of the cable's input for RG-62 (Z_0 = 93 ohm) at 2 MHz.  Every passive
      load lies inside the unit circle.  Shaded: the inputs that need more than I_lim = 0.9 A at the full-power
      envelope (100 V at 2 MHz) behind R_S = 47 ohm; dashed outline: the same behind R_S = 93 ohm.  A cable of
      length l turns the load's reflection Gamma_L clockwise by 2 omega l / v on a circle of radius |Gamma_L|:
      300 pF (on the unit circle), 93 ohm in series with 300 pF, and the illustrative piezo of
      general_load_sim.py (C0 = 300 pF, series resonance 2 MHz, Q_m = 30), whose Gamma_L from 1.5 to 2.6 MHz
      is also drawn.  Crosses: the worst length, Gamma_c = -|Gamma_L|.
  (b) the current at the full-power envelope, 100 V at 2 MHz, against the length of RG-62 for the four
      cases, from the same equations, with the simulated peak currents of general_load_sim.py.
  (c) SPICE: the step of 10 V across the load's capacitance behind 5 m of RG-62 (cable as a ladder of 0.1 m
      sections), unterminated, with 93 ohm in series at the load, and with R_S = 93 ohm.
  (d) |V_C / V_th| behind 5 m of RG-62 from the telegrapher's equation, V_th being the amplifier's Thevenin
      voltage at outi: the three cases of (c), the piezo (across C0), and 300 pF without cable.

Prints the numbers used in the text.

Usage: python make_general_load_figure.py
"""
import json
import math
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch
from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter

import cable_options as CO
import general_load_sim as G
import hvamp_sim as H
import make_figures as MF

sys.stdout.reconfigure(encoding="utf-8")
C = MF.COLORS
CL, SR, I_LIM, F0 = 300e-12, 2250e6, 0.9, 2e6
Z0, CP = CO.CABLES["RG-62"]
V_C = 1 / (Z0 * CP * 1e-12)
CASES = {  # label: (load, R_S, colour, marker)
    "300 pF, unterminated": ("C", 47.0, C["primary"], "o"),
    "93 Ω + 300 pF at the load": ("RC93", 47.0, C["brown_accent"], "s"),
    "300 pF, $R_S$ = 93 Ω": ("C", 93.0, C["purple_accent"], "v"),
    "piezo, unterminated": ("BVD", 47.0, C["teal_accent"], "D"),
}
SPICE_SINES = {  # general_load_sim.py key: (case label, cable length in m)
    "piezo, no cable": ("piezo, unterminated", 0.0),
    "piezo, RG-62 5 m": ("piezo, unterminated", 5.0),
    "RG-62 23.8 m, 300 pF": ("300 pF, unterminated", 23.8),
    "RG-62 24.4 m, 93 ohm at the load": ("93 Ω + 300 pF at the load", 24.4),
    "RG-62 23.8 m, R_S = 93 ohm": ("300 pF, $R_S$ = 93 Ω", 23.8),
}


def v_env(f):
    return np.minimum(100.0, SR / (2 * np.pi * f))


def z_load(key, f):
    w = 2 * np.pi * np.asarray(f, dtype=float)
    if key == "C":
        return 1 / (1j * w * CL)
    if key == "RC93":
        return 93.0 + 1 / (1j * w * CL)
    zm = G.R_M + 1j * w * G.L_M + 1 / (1j * w * G.C_M)
    return 1 / (1j * w * G.C_0 + 1 / zm)


def gamma(z, z0=Z0):
    return (z - z0) / (z + z0)


def z_from_gamma(g, z0=Z0):
    with np.errstate(divide="ignore", invalid="ignore"):
        return z0 * (1 + g) / (1 - g)


def main():
    MF.style()
    cur = json.loads((H.RESULTS / "cable_stability_curves.json").read_text(encoding="utf-8"))
    fz = np.array(cur["zout"]["f"])
    zo = np.array(cur["zout"]["re"]) + 1j * np.array(cur["zout"]["im"])

    def zo_at(f):
        return np.interp(f, fz, zo.real) + 1j * np.interp(f, fz, zo.imag)

    def i_of_length(key, rs, f, length):
        """Current into the cable, Eq. (105): Z_c from Gamma_c = Gamma_L e^{-2j theta}."""
        gc = gamma(z_load(key, f)) * np.exp(-2j * 2 * np.pi * f * np.asarray(length) / V_C)
        return v_env(f) / np.abs(rs + zo_at(f) + z_from_gamma(gc))

    def i_worst(key, rs, f):
        """The largest current over all lengths: Gamma_c on its circle of radius |Gamma_L|."""
        f = np.atleast_1d(f)
        zs = rs + zo_at(f)
        gl = np.abs(gamma(z_load(key, f)))
        ph = np.linspace(0, 2 * np.pi, 1441)[:, None]
        gc = gl[None, :] * np.exp(1j * ph)
        return (v_env(f)[None, :] / np.abs(zs[None, :] + z_from_gamma(gc))).max(axis=0)

    def vc_over_vth(key, rs, f, length):
        """Across the load's capacitance, Eq. (105): V(l) = A e^{-j theta} (1 + Gamma_L)."""
        zs = rs + zo_at(f)
        gs, gl = gamma(zs), gamma(z_load(key, f))
        th = 2 * np.pi * f * length / V_C
        vl = (1 - gs) * (1 + gl) * np.exp(-1j * th) / (2 * (1 - gs * gl * np.exp(-2j * th)))
        if key == "RC93":
            vl = vl / (1 + 1j * 2 * np.pi * f * 93.0 * CL)
        return vl

    fig = plt.figure(figsize=(6.5, 8.3), constrained_layout=True)
    gsp = fig.add_gridspec(2, 2, height_ratios=[1.2, 1.0])
    a, b = fig.add_subplot(gsp[0, 0]), fig.add_subplot(gsp[0, 1])
    c, d = fig.add_subplot(gsp[1, 0]), fig.add_subplot(gsp[1, 1])
    # (a) reflection-coefficient plane at 2 MHz
    unit = Circle((0, 0), 1, transform=a.transData, fill=False)
    for r in (0.2, 0.5, 1, 2, 5):
        g = Circle((r / (1 + r), 0), 1 / (1 + r), fill=False, color="#D0D0D0", lw=0.5)
        a.add_patch(g)
        g.set_clip_path(unit)
    for x in (0.2, 0.5, 1, 2, 5):
        for sgn in (1, -1):
            g = Circle((1, sgn / x), 1 / x, fill=False, color="#D0D0D0", lw=0.5)
            a.add_patch(g)
            g.set_clip_path(unit)
    a.plot([-1, 1], [0, 0], color="#D0D0D0", lw=0.5)
    xx = np.linspace(-1.0, 1.0, 801)
    gx, gy = np.meshgrid(xx, xx)
    gg = gx + 1j * gy
    inside = np.abs(gg) <= 1.0
    for rs, col, filled in ((47.0, C["warm_accent"], True), (93.0, C["purple_accent"], False)):
        i_need = np.where(inside, 100.0 / np.abs(rs + zo_at(F0) + z_from_gamma(gg)), np.nan)
        if filled:
            a.contourf(gx, gy, i_need, levels=[I_LIM, 1e9], colors=[col], alpha=0.22)
            a.contour(gx, gy, i_need, levels=[I_LIM], colors=[col], linewidths=1.0)
        else:
            a.contour(gx, gy, i_need, levels=[I_LIM], colors=[col], linewidths=1.2, linestyles=[MF.DASH])
    a.add_patch(Circle((0, 0), 1, fill=False, color=C["text"], lw=1.2))
    for key, col, mk in (("C", C["primary"], "o"), ("RC93", C["brown_accent"], "s"), ("BVD", C["teal_accent"], "D")):
        gl = complex(gamma(z_load(key, F0)))
        if key != "C":
            a.add_patch(Circle((0, 0), abs(gl), fill=False, color=col, lw=1.2, ls=MF.DASH))
        a.plot(gl.real, gl.imag, mk, color=col, ms=5, mfc="white", mew=1.2, zorder=6)
        a.plot(-abs(gl), 0, "x", color=col, ms=5, mew=1.2, zorder=6)
    fp = np.linspace(1.5e6, 2.6e6, 2000)
    gp = gamma(z_load("BVD", fp))
    a.plot(gp.real, gp.imag, color=C["teal_accent"], lw=1.5, zorder=5)
    r_arc = abs(complex(gamma(z_load("RC93", F0))))
    ang = np.radians(np.linspace(82, 42, 40))
    a.plot(r_arc * np.cos(ang), r_arc * np.sin(ang), color=C["text"], lw=0.9)
    a.annotate("", xy=(r_arc * np.cos(ang[-1]), r_arc * np.sin(ang[-1])),
               xytext=(r_arc * np.cos(ang[-3]), r_arc * np.sin(ang[-3])),
               arrowprops=dict(arrowstyle="->", color=C["text"], lw=0.9))
    a.text(0.30, 0.60, "longer cable", ha="center", va="top", color=C["text"])
    a.annotate("short", xy=(-0.99, 0.03), xytext=(-1.05, 0.70), ha="left", va="bottom", color=C["text"],
               arrowprops=dict(arrowstyle="-", color=C["text"], lw=0.6))
    a.text(0.97, 0.02, "open", ha="right", va="bottom", color=C["text"])
    a.text(-1.04, 1.12, "$Z_0$ = 93 Ω, 2 MHz", ha="left", va="top", color=C["annotation"])
    handles = [Patch(facecolor=C["warm_accent"], alpha=0.35, edgecolor=C["warm_accent"],
                     label="needs > 0.9 A with $R_S$ = 47 Ω at the amplifier"),
               Line2D([], [], color=C["purple_accent"], lw=1.2, ls=MF.DASH,
                      label="needs > 0.9 A with $R_S$ = 93 Ω at the amplifier"),
               Line2D([], [], color=C["primary"], marker="o", mfc="white", ls="none", label="300 pF at the load"),
               Line2D([], [], color=C["brown_accent"], marker="s", mfc="white", ls=MF.DASH,
                      label="93 Ω in series with 300 pF at the load"),
               Line2D([], [], color=C["teal_accent"], marker="D", mfc="white", ls=MF.DASH, label="piezo at the load, 2 MHz"),
               Line2D([], [], color=C["teal_accent"], lw=1.5, label="piezo at the load, 1.5 to 2.6 MHz")]
    a.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.01), ncol=1, frameon=False,
             handlelength=1.8, borderaxespad=0.0)
    a.set_xlim(-1.06, 1.06)
    a.set_ylim(-1.86, 1.14)
    a.set_aspect("equal")
    a.set_xticks([])
    a.set_yticks([])
    for sp in a.spines.values():
        sp.set_visible(False)
    # (b) current at 100 V and 2 MHz against the length of RG-62
    ln = np.linspace(0, 60, 3001)
    short = {"300 pF, unterminated": "$R_S$ = 47 Ω, load 300 pF",
             "93 Ω + 300 pF at the load": "$R_S$ = 47 Ω, load 93 Ω + 300 pF in series",
             "300 pF, $R_S$ = 93 Ω": "$R_S$ = 93 Ω, load 300 pF",
             "piezo, unterminated": "$R_S$ = 47 Ω, load piezo"}
    for lab, (key, rs, col, mk) in CASES.items():
        b.plot(ln, i_of_length(key, rs, F0, ln), color=col, lw=1.5, label=short[lab])
    res = json.loads((H.RESULTS / "general_load_sim.json").read_text(encoding="utf-8"))
    for skey, (lab, length) in SPICE_SINES.items():
        key, rs, col, mk = CASES[lab]
        b.plot(length, res["sine"][skey]["i_rs_peak_A"], mk, color=col, ms=5, mfc="white", mew=1.2, zorder=6,
               clip_on=False)
    b.axhline(I_LIM, color=C["text"], lw=1.0, ls=MF.DASH)
    b.text(59, I_LIM + 0.03, "0.9 A", ha="right", va="bottom", color=C["text"])
    b.set_xlim(0, 60)
    b.set_ylim(0, 2.45)
    b.set_xlabel("Length of RG-62 (m)")
    b.set_ylabel("Current at 100 V and 2 MHz (A)")
    # (c) SPICE steps behind 5 m of RG-62
    sim = json.loads((H.RESULTS / "general_load_sim_curves.json").read_text(encoding="utf-8"))
    keys5 = (("RG-62 5 m, 300 pF", "$R_S$ = 47 Ω, load 300 pF", C["primary"], "C", 47.0),
             ("RG-62 5 m, 93 ohm at the load", "$R_S$ = 47 Ω, load 93 Ω + 300 pF", C["brown_accent"], "RC93", 47.0),
             ("RG-62 5 m, R_S = 93 ohm", "$R_S$ = 93 Ω, load 300 pF", C["purple_accent"], "C", 93.0))
    for key, lab, col, lk, rs in keys5:
        cc = sim["step"][key]
        c.plot(np.array(cc["t"]) * 1e6 - 0.2, np.array(cc["v_load"]), color=col, lw=1.5, label=lab)
    c.axhline(5.0, color=C["text"], lw=0.8, ls=MF.DASH)
    c.set_xlim(-0.05, 1.2)
    c.set_ylim(-6, 8.5)
    c.set_xlabel("Time after the step (µs)")
    c.set_ylabel("Across the load's capacitance (V)")
    c.text(0.97, 0.89, "5 m of RG-62, SPICE", transform=c.transAxes, ha="right", va="top", color=C["annotation"])
    # (d) |V_C / V_th| behind 5 m of RG-62
    fd = np.logspace(5, np.log10(3e7), 4000)
    for key, lab, col, lk, rs in keys5:
        d.semilogx(fd / 1e6, 20 * np.log10(np.abs(vc_over_vth(lk, rs, fd, 5.0))), color=col, lw=1.5, label=lab)
    d.semilogx(fd / 1e6, 20 * np.log10(np.abs(vc_over_vth("BVD", 47.0, fd, 5.0))), color=C["teal_accent"], lw=1.0,
               label="$R_S$ = 47 Ω, load piezo")
    d.semilogx(fd / 1e6, 20 * np.log10(np.abs(1 / (1 + 1j * 2 * np.pi * fd * CL * (47.0 + zo_at(fd))))),
               color=C["neutral"], lw=1.0, ls=":", label="$R_S$ = 47 Ω, 300 pF, no cable")
    d.axhline(-3, color=C["text"], lw=0.8, ls=MF.DASH)
    d.set_xlim(0.1, 30)
    d.set_ylim(-15, 8)
    d.xaxis.set_major_locator(FixedLocator([0.1, 0.3, 1, 3, 10, 30]))
    d.xaxis.set_major_formatter(FixedFormatter(["0.1", "0.3", "1", "3", "10", "30"]))
    d.xaxis.set_minor_formatter(NullFormatter())
    d.set_xlabel("Frequency (MHz)")
    d.set_ylabel(r"$|V_C/V_{\mathrm{th}}|$ (dB)")
    d.text(0.97, 0.89, "5 m of RG-62", transform=d.transAxes, ha="right", va="top", color=C["annotation"])
    for ax, tag in zip((a, b, c, d), "abcd"):
        ax.text(0.97 if tag != "b" else 0.03, 0.99 if tag == "a" else 0.97, f"({tag})", transform=ax.transAxes,
                ha="right" if tag != "b" else "left", va="top")
    cases = [Line2D([], [], color=C["primary"], lw=1.5, label="$R_S$ = 47 Ω at the amplifier, 300 pF at the load"),
             Line2D([], [], color=C["brown_accent"], lw=1.5,
                    label="$R_S$ = 47 Ω at the amplifier,\n93 Ω in series with 300 pF at the load"),
             Line2D([], [], color=C["neutral"], lw=1.0, ls=":", label="$R_S$ = 47 Ω at the amplifier, 300 pF, no cable (d)"),
             Line2D([], [], color=C["purple_accent"], lw=1.5, label="$R_S$ = 93 Ω at the amplifier, 300 pF at the load"),
             Line2D([], [], color=C["teal_accent"], lw=1.5, label="$R_S$ = 47 Ω at the amplifier, piezo at the load"),
             Line2D([], [], color=C["neutral"], marker="o", mfc="white", mew=1.2, ls="none",
                    label="simulated peak current, limited (b)")]
    fig.legend(handles=cases, loc="outside lower center", ncol=2, frameon=False, handlelength=1.8, columnspacing=1.2)
    MF.export(fig, "fig29_general_load")
    print("fig29 done")

    # numbers for the text
    zs2 = complex(zo_at(F0))
    print(f"RG-62: Z0 {Z0} ohm, v {V_C:.4g} m/s, lambda/2 at 2 MHz {V_C / F0 / 2:.1f} m; Z_o(2 MHz) = {zs2:.3f} ohm")
    for key in ("C", "RC93", "BVD"):
        zl = complex(z_load(key, F0))
        gl = gamma(zl)
        s = (1 + abs(gl)) / (1 - abs(gl)) if abs(gl) < 1 - 1e-12 else float("inf")
        print(f"{key}: Z_L(2 MHz) = {zl:.1f}, Gamma_L = {gl:.3f}, |Gamma_L| = {abs(gl):.3f}, S = {s:.2f}, "
              f"Z0/S = {Z0/s:.1f} ohm, Z0*S = {Z0*s:.0f} ohm")
    for lab, (key, rs, col, mk) in CASES.items():
        iw = float(i_worst(key, rs, F0)[0])
        gl = abs(complex(gamma(z_load(key, F0))))
        s = (1 + gl) / (1 - gl) if gl < 1 - 1e-12 else float("inf")
        bound = 100.0 / (rs + zs2.real + Z0 / s)
        il = i_of_length(key, rs, F0, ln)
        k = int(np.argmax(il))
        safe = ln[il <= I_LIM]
        first_over = ln[np.nonzero(il > I_LIM)[0][0]] if (il > I_LIM).any() else float("nan")
        at = {L: float(i_of_length(key, rs, F0, L)) for L in (0.0, 5.0, 23.8, 24.4)}
        print(f"{lab}: worst over all lengths {iw:.3f} A (bound {bound:.3f} A), at {ln[k]:.2f} m; least {il.min():.3f} A "
              f"at {ln[np.argmin(il)]:.1f} m; first length above 0.9 A {first_over:.2f} m; at 0/5/23.8/24.4 m: "
              + ", ".join(f"{v:.3f}" for v in at.values()))
    for rs in (47.0, 93.0):
        den = 100.0 / I_LIM - (rs + zs2.real)
        print(f"R_S = {rs}: Eq. (108) at 2 MHz needs Re Z_s + Z0/S > {100/I_LIM:.1f} ohm: S < "
              f"{Z0/den if den > 0 else float('inf'):.2f}, |Gamma_L| < {(Z0/den - 1)/(Z0/den + 1) if den > 0 else 1:.3f}")
    for key, lab, col, lk, rs in keys5:
        h = np.abs(vc_over_vth(lk, rs, fd, 5.0))
        k = int(np.argmax(h))
        f3 = fd[np.nonzero(h < 10 ** (-3 / 20))[0][0]]
        print(f"5 m RG-62, {lab}: peak {20*math.log10(h[k]):+.2f} dB at {fd[k]/1e6:.2f} MHz, -3 dB at {f3/1e6:.2f} MHz")
    hp = np.abs(vc_over_vth("BVD", 47.0, fd, 5.0))
    kmin = int(np.argmin(np.where((fd > 1.5e6) & (fd < 2.5e6), hp, 9)))
    print(f"piezo behind 5 m: {20*math.log10(hp[kmin]):+.1f} dB at {fd[kmin]/1e6:.3f} MHz; peak "
          f"{20*math.log10(hp.max()):+.2f} dB at {fd[np.argmax(hp)]/1e6:.2f} MHz")
    h0 = np.abs(1 / (1 + 1j * 2 * np.pi * fd * CL * (47.0 + zo_at(fd))))
    print(f"300 pF without cable: -3 dB at {fd[np.nonzero(h0 < 10 ** (-3 / 20))[0][0]]/1e6:.2f} MHz")
    # at 5 m the input looks like a short where omega l/v + arctan(omega C_L Z0) = pi/2; |Gamma_L| of 93 ohm there
    ff = np.linspace(1e6, 2e7, 200001)
    k = int(np.argmin(np.abs(2 * np.pi * ff * 5.0 / V_C + np.arctan(2 * np.pi * ff * CL * Z0) - np.pi / 2)))
    print(f"5 m RG-62 with 300 pF: input short at {ff[k]/1e6:.2f} MHz, where 93 ohm + 300 pF has |Gamma_L| = "
          f"{abs(complex(gamma(z_load('RC93', ff[k])))):.3f}; 1/(4 pi C_L Z0) = {1/(4*math.pi*CL*Z0)/1e6:.2f} MHz, "
          f"1/(2 pi C_L Z0) = {1/(2*math.pi*CL*Z0)/1e6:.2f} MHz")
    # the piezo: resonances, impedance at f_s, the voltage left across it without cable, R_S's dissipation
    fpz = np.linspace(1.8e6, 2.3e6, 200001)
    zp = z_load("BVD", fpz)
    zl = complex(z_load("BVD", F0))
    div = abs(zl / (47.0 + zs2 + zl))
    i0 = 100.0 / abs(47.0 + zs2 + zl)
    print(f"piezo: |Z| min {np.abs(zp).min():.1f} ohm at {fpz[np.argmin(np.abs(zp))]/1e6:.4f} MHz, max "
          f"{np.abs(zp).max():.0f} ohm at {fpz[np.argmax(np.abs(zp))]/1e6:.4f} MHz; f_p = f_s sqrt(1 + C_m/C_0) = "
          f"{G.F_S*math.sqrt(1 + G.C_M/G.C_0)/1e6:.4f} MHz; omega_s C0 R_m = {2*math.pi*F0*G.C_0*G.R_M:.3f}; "
          f"no cable at 100 V: {i0:.3f} A, |Z_L/(Z_s + Z_L)| = {div:.3f}, R_S {i0**2*47/2:.1f} W, R_m "
          f"{(100*div/G.R_M)**2*G.R_M/2:.1f} W")
    i_c = 2 * np.pi * F0 * CL * 100.0
    print(f"93 ohm at the load, 100 V across 300 pF at 2 MHz: current {i_c:.3f} A, dissipation {i_c**2*93/2:.2f} W")
    print(f"R_S = 93 ohm, 300 pF at 0 m: {float(i_of_length('C', 93.0, F0, 0.0)):.3f} A; with 100 V across R_S alone "
          f"(input short): {100**2/(2*93):.1f} W")


if __name__ == "__main__":
    main()
