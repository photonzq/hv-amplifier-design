"""Balanced and multi-conductor cables between the amplifier and a capacitive load, in closed form; no
simulation.  Four questions:

1. What an unshielded two-wire line (twin-lead, window or ladder line) radiates.  The line: two round
   wires of diameter d at centre spacing s in air, with Ari and Giri's Z_c = 120 cosh^-1(D/d) (Sensor
   and Simulation Note 301, 1987, Figure 1, their D being our s), so s = d cosh(Z0/120 ohm);
   C' = 1/(c Z0), L' = Z0/c.  Cases 300, 450 and 600 ohm with 20, 18 and 12 AWG wire (d = 0.81, 1.02,
   2.05 mm); lengths 0.1, 1 and 3 m.  The radiation resistance is Ianconescu and Vulfin's Eq. (36)
   (arXiv:1701.04878v3, identical to Storer and King's Eq. (5), Proc. IRE 39, 1408 (1951), for a
   lossless line):
       r_rad = 60 ohm (k d)^2 [1 - sinc(4kL)] (1 + |Gamma|^2) / |1 - Gamma exp(-4jkL)|^2 ,
   with their d the spacing (our s), 2L the length (our l), Gamma = (Z_L - Z0)/(Z_L + Z0) the load's
   reflection coefficient (Z_L = 1/(j omega C_L)), sinc(x) = sin(x)/x, and r_rad defined with the rms
   current at the generator, P_rad = r_rad |I(-L)|^2.  For a short line (kl << 1) it reduces to
       r_rad = 20 ohm (k s)^2 (k l)^2 (1 + |Z_L|^2 / Z0^2) ,
   the sum of a loop of area s l (a magnetic dipole) and the wires' charges (an electric dipole); both
   forms are printed.  A common-mode current on the line radiates as a short electric dipole of
   uniform current, R = 80 pi^2 (l/lambda)^2, from the same electric-dipole term.
2. The quasi-static field around the line, s << r << l: a two-dimensional dipole,
   |E| = C' V0 s / (2 pi eps0 r^2), |H| = I0 s / (2 pi r^2), and the EMF omega mu0 |H| A in a victim
   loop of area A = 10 cm^2.
3. The line's inductance with the load behind R_S = 47 ohm: the longest line that does not peak,
   l_max = R_S^2 C_L / (2 L' - R_S^2 C'), and the exact response (cable_options.response).
4. A shielded pair (twinax) and a triax: Ari and Giri's line matrices for two wires in a circular shield
   (Note 301, Figure 10), reduced to the symmetric pair (D1 = D2 = s/2, theta12 = pi, r1 = r2 = d/2,
   r_s = D/2): L'11 = (mu0/2pi) ln((r_s^2 - h^2)/(r_s r)), L'12 = (mu0/2pi) ln((r_s^2 + h^2)/(2 h r_s)),
   h = s/2, r = d/2; differential impedance Z_diff = (v/pi... ) see main(); the self capacitance of one
   conductor against the other and the shield, and the capacitance per side in antiphase drive,
   2/(v Z_diff).  Belden 9207's construction (data sheet: conductor 0.036 in, insulation 0.083 in on
   each conductor, polyethylene over the pair 0.236 in, velocity 66 %) checks the formula against its
   specified 100 ohm and 75.5 pF/m.  For Belden 9222 (triax: insulation 0.12 in, inner jacket 0.177 in,
   101 pF/m centre to inner shield), the capacitance between the shields from the coaxial formula
   2 pi eps0 eps_r / ln(b/a), with polyethylene (eps_r = 2.3) and an inner braid 0.3-0.4 mm thick
   (assumed), and what a guard driven at the signal's voltage would have to supply.

Operating points: 2 MHz with 100 V amplitude across 300 pF (I0 = 0.377 A), and 10 MHz at the same
0.377 A (20 V).

Results go to ../sim/results/balanced_line_fields.json.

Usage: python balanced_line_fields.py
"""
import cmath
import json
import math
from pathlib import Path

import cable_options as CO

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sim" / "results" / "balanced_line_fields.json"
C0, ETA0, EPS0, MU0 = 2.99792458e8, 376.730313, 8.8541878128e-12, 4e-7 * math.pi
LINES = {"300 ohm": (300.0, 0.81e-3), "450 ohm": (450.0, 1.02e-3), "600 ohm": (600.0, 2.05e-3)}
LENGTHS = (0.1, 1.0, 3.0)
C_L, R_S = 300e-12, 47.0
POINTS = ((2e6, 100.0), (10e6, 0.377 / (2 * math.pi * 10e6 * C_L)))


def r_rad_iv(z0, s, length, f, cl=C_L):
    """Ianconescu and Vulfin's Eq. (36) for a lossless two-wire line in air (rms convention)."""
    k = 2 * math.pi * f / C0
    zl = 1 / (1j * 2 * math.pi * f * cl)
    gam = (zl - z0) / (zl + z0)
    big_l = length / 2
    x = 4 * k * big_l
    sinc = math.sin(x) / x
    return 60.0 * (k * s) ** 2 * (1 - sinc) * (1 + abs(gam) ** 2) / abs(1 - gam * cmath.exp(-4j * k * big_l)) ** 2


def r_rad_short(z0, s, length, f, cl=C_L):
    k = 2 * math.pi * f / C0
    zl = 1 / (2 * math.pi * f * cl)
    return 20.0 * (k * s) ** 2 * (k * length) ** 2 * (1 + (zl / z0) ** 2)


def main():
    res = {"two_wire": {}}
    for name, (z0, d) in LINES.items():
        s = d * math.cosh(z0 / 120.0)
        cp, lp = 1 / (C0 * z0), z0 / C0
        lmax = R_S ** 2 * C_L / (2 * lp - R_S ** 2 * cp)
        rec = dict(z0=z0, d_mm=d * 1e3, s_mm=s * 1e3, c_pF_per_m=cp * 1e12, l_nH_per_m=lp * 1e9,
                   c_side_antiphase_pF_per_m=2 * cp * 1e12, l_max_no_peaking_m=lmax, lengths={})
        print(f"{name}: s = {s*1e3:.1f} mm, C' = {cp*1e12:.2f} pF/m (antiphase per side {2*cp*1e12:.1f}), "
              f"L' = {lp*1e9:.0f} nH/m, longest line without peaking behind 47 ohm into 300 pF {lmax:.2f} m")
        for ln in LENGTHS:
            h, _ = CO.response(z0, cp * 1e12, ln, R_S)
            summ = CO.summarize(h, _)
            r = dict(f3_MHz=summ["f3_MHz"], peak_dB=summ["peak_dB"], points={})
            for f, v0 in POINTS:
                i0 = 2 * math.pi * f * C_L * v0
                r_iv, r_sh = r_rad_iv(z0, s, ln, f), r_rad_short(z0, s, ln, f)
                p_iv = r_iv * i0 ** 2 / 2
                lam = C0 / f
                r_cm = 80 * math.pi ** 2 * (ln / lam) ** 2
                near = {}
                for rr in (0.1, 0.3, 1.0):
                    e = cp * v0 * s / (2 * math.pi * EPS0 * rr ** 2)
                    hh = i0 * s / (2 * math.pi * rr ** 2)
                    near[f"{rr:g} m"] = dict(E_V_per_m=e, H_A_per_m=hh, emf_10cm2_mV=2 * math.pi * f * MU0 * hh * 1e-3 * 1e3)
                r["points"][f"{f/1e6:g} MHz"] = dict(V0=v0, I0=i0, r_rad_eq36=r_iv, r_rad_short=r_sh, P_rad_W=p_iv,
                                                     R_common_mode=r_cm, P_cm_10mA_W=0.5 * r_cm * 1e-4, near=near)
                print(f"   l = {ln:g} m, {f/1e6:g} MHz, {v0:.0f} V, {i0:.3f} A: r_rad Eq. (36) {r_iv:.3e} ohm, short-line form "
                      f"{r_sh:.3e} ohm, radiated {p_iv:.2e} W; common mode 10 mA: {0.5*r_cm*1e-4:.1e} W; at 0.1 m "
                      f"{near['0.1 m']['E_V_per_m']:.3g} V/m, {near['0.1 m']['H_A_per_m']*1e3:.3g} mA/m, "
                      f"{near['0.1 m']['emf_10cm2_mV']:.3g} mV; at 1 m {near['1 m']['E_V_per_m']:.3g} V/m")
            print(f"   l = {ln:g} m: behind 47 ohm into 300 pF: -3 dB at {summ['f3_MHz']:.2f} MHz, peaking {summ['peak_dB']:.2f} dB")
            rec["lengths"][f"{ln:g} m"] = r
        res["two_wire"][name] = rec
    # Pockels cell: 10 cm of the 300 ohm line into 10 pF
    z0, d = LINES["300 ohm"]
    l_line, c_tot = 0.1 * z0 / C0, 10e-12 + 0.1 / (z0 * C0)
    res["pockels_10cm_300ohm_10pF"] = dict(L_nH=l_line * 1e9, C_pF=c_tot * 1e12,
                                           f_LC_MHz=1 / (2 * math.pi * math.sqrt(l_line * c_tot)) / 1e6, delay_ns=0.1 / C0 * 1e9)
    print("Pockels cell, 10 cm of 300 ohm into 10 pF:", {k: round(v, 3) for k, v in res["pockels_10cm_300ohm_10pF"].items()})
    # twinax, Belden 9207: Ari and Giri's Figure 10 for the symmetric pair
    inch = 25.4e-3
    d, s, dsh, vf = 0.036 * inch, 0.083 * inch, 0.236 * inch, 0.66
    er = 1 / vf ** 2
    r, h, rs = d / 2, s / 2, dsh / 2
    la = math.log((rs ** 2 - h ** 2) / (rs * r))
    lm = math.log((rs ** 2 + h ** 2) / (2 * h * rs))
    v = vf * C0
    z_diff = v * (MU0 / math.pi) * (la - lm)          # 2 (L'11 - L'12) times v
    eps = EPS0 * er
    c11 = 2 * math.pi * eps * la / (la ** 2 - lm ** 2)  # one conductor against the other and the shield
    c_side = 2 * math.pi * eps / (la - lm)              # each side in antiphase drive
    res["twinax_9207"] = dict(d_mm=d * 1e3, s_mm=s * 1e3, D_mm=dsh * 1e3, eps_r=er, Z_diff=z_diff,
                              thin_wire_formula=(120 / math.sqrt(er)) * math.log((2 * s / d) * (1 - (s / dsh) ** 2) / (1 + (s / dsh) ** 2)),
                              C11_pF_per_m=c11 * 1e12, C_side_antiphase_pF_per_m=c_side * 1e12,
                              C_side_from_Zdiff_pF_per_m=2 / (v * 100.0) * 1e12)
    print("twinax 9207:", {k: round(x, 3) for k, x in res["twinax_9207"].items()})
    # triax, Belden 9222: the capacitance between the shields, and a driven guard
    tri = {}
    for braid in (0.3e-3, 0.4e-3):
        a = 0.12 * inch / 2 + braid
        b = 0.177 * inch / 2
        c_go = 2 * math.pi * EPS0 * 2.3 / math.log(b / a)
        tri[f"braid {braid*1e3:.1f} mm"] = dict(a_mm=a * 1e3, b_mm=b * 1e3, C_guard_pF_per_m=c_go * 1e12,
                                                guard_current_2m_2MHz_100V_A=2 * math.pi * 2e6 * c_go * 2.0 * 100.0)
    tri["plain coax current, 2 m, 2 MHz, 100 V (A)"] = 2 * math.pi * 2e6 * 101e-12 * 2.0 * 100.0
    for f in (2e6, 10e6):
        x = 2 * math.pi * f * R_S * C_L
        tri[f"guard mismatch from outi at {f/1e6:g} MHz"] = x / math.sqrt(1 + x * x)
    res["triax_9222"] = tri
    print("triax 9222:", json.dumps(tri, indent=1))
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
