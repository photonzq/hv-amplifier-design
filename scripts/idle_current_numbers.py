"""Numbers of Section 5.19's part on the idle current: the output pair at 50 mA and at 30 mA idle, without simulation.

  f_T of the output transistors at the operating point (V_CE = 120 V), from onsemi's Gummel-Poon cards
      (sim/models/_lib/onsemi_bjt.lib) as g_m / (2 pi (C_pi + C_mu)), with C_pi the emitter junction's depletion
      capacitance plus the transit-time charge's derivative, and C_mu the internal share (XCJC) of the collector
      junction's capacitance, the convention of Section 3.5 (28.8 pF and 33.7 pF at 50 mA);
  the output stage's lag at the crossover with each load, Eqs. (34)-(36) of Section 3.5 with the new f_T;
  the pair's incremental output resistance at idle, (V_T/I_q + R_O)/2, against R_O + V_T/I for one half at 0.38 A;
  the trim sensitivity of Eqs. (8)-(9), the R_B1 for 30 mA, the thermal loop gain of Eq. (10), and the crossover
      current after the 144 mV of junction self-heating that Section 3.1 estimates at sustained full power;
  the dissipation at idle;
  a DC output held near a rail: the opposite output transistor's idle current against the MJE15034's DC line
      (data sheet Fig. 2, case at 25 C, as digitised in make_figures.soa_line for Figure 28) and against that line
      derated by 0.86 for a 60 C case (MJE5731 Fig. 4, Section 5.13); and the opposite driver's standing current;
and draws fig39_dc_hold_soa: the DC line, its derated copy, and the DC-hold operating points for both idle currents.

Results go to ../sim/results/idle_current_numbers.json.

Usage: python idle_current_numbers.py
"""
import json
import math

import matplotlib.pyplot as plt
import numpy as np

import hvamp_sim as H
import make_figures as MF

VT = 0.025865                 # 27 C, the simulations' temperature
R_O, R_S, V_R, V_CE_IDLE = 1.0, 47.0, 120.0, 120.0
F_C = 7.59e6                  # analytical crossover without load (Table E)
F_T_DRV, C_NODE, C_MU_PAIR = 153.7e6, 13.43e-12, 62.45e-12   # Section 3.5
LOADS = {"no load": None, "300 pF": 300e-12, "1 nF": 1e-9, "10 nF": 10e-9}
DERATE_60C = 0.86             # Section 5.13, from the MJE5731's Fig. 4
I_DRV, RTH_DRV = 24.5e-3, 17.9   # drivers' standing current (Eq. (9)) and KSC3503/KSA1381 junction-to-case (Section 3.1)
OUT = H.RESULTS / "idle_current_numbers.json"

CARDS = {
    "MJE15034": dict(IS=3.92866e-12, NF=1.02215, VAF=15.3399, VAR=153.399, IKF=0.160087, IKR=1.60087, NR=1.10885,
                     CJE=1.61534e-09, VJE=0.698417, MJE=0.382854, TF=1.03079e-09, XTF=1000, VTF=100000, ITF=42.9041,
                     CJC=1.04458e-10, VJC=0.441587, MJC=0.23, XCJC=1.0, FC=0.8),
    "MJE15035": dict(IS=5.81508e-15, NF=0.85, VAF=40.5017, VAR=148.639, IKF=0.897023, IKR=7.05393, NR=0.894461,
                     CJE=1.5597e-09, VJE=0.99, MJE=0.554057, TF=1.35882e-09, XTF=1000, VTF=467.207, ITF=58.3338,
                     CJC=1.58888e-10, VJC=0.4, MJC=0.23, XCJC=0.786287, FC=0.8),
}


def q_dep(v, cj, vj, m, fc):
    """Depletion charge of a junction (SPICE), with the linear extension above fc*vj."""
    if v < fc * vj:
        return cj * vj / (1 - m) * (1 - (1 - v / vj) ** (1 - m))
    f1 = vj / (1 - m) * (1 - (1 - fc) ** (1 - m))
    f2 = (1 - fc) ** (1 + m)
    f3 = 1 - fc * (1 + m)
    return cj * (f1 + (f3 * (v - fc * vj) + m / (2 * vj) * (v ** 2 - (fc * vj) ** 2)) / f2)


def gp(card, vbe, vbc):
    c = card
    ibf = c["IS"] * (math.exp(vbe / (c["NF"] * VT)) - 1)
    ibr = c["IS"] * (math.exp(vbc / (c["NR"] * VT)) - 1)
    q1 = 1 / (1 - vbc / c["VAF"] - vbe / c["VAR"])
    q2 = ibf / c["IKF"] + ibr / c["IKR"]
    qb = q1 / 2 * (1 + math.sqrt(1 + 4 * q2))
    ic = (ibf - ibr) / qb
    tff = c["TF"] * (1 + c["XTF"] * (ibf / (ibf + c["ITF"])) ** 2 * math.exp(vbc / (1.44 * c["VTF"])))
    qbe = tff * ibf / qb + q_dep(vbe, c["CJE"], c["VJE"], c["MJE"], c["FC"])
    qbc = c["XCJC"] * q_dep(vbc, c["CJC"], c["VJC"], c["MJC"], c["FC"])
    return ic, qbe, qbc


def f_t(card, ic_target, vce):
    lo, hi = 0.3, 1.2
    for _ in range(200):
        vbe = 0.5 * (lo + hi)
        if gp(card, vbe, vbe - vce)[0] > ic_target:
            hi = vbe
        else:
            lo = vbe
    h = 1e-6
    ic1, qbe1, _ = gp(card, vbe + h, vbe - vce)
    ic0, qbe0, _ = gp(card, vbe - h, vbe - vce)
    gm = (ic1 - ic0) / (2 * h)
    cpi = (qbe1 - qbe0) / (2 * h)
    _, _, qbc1 = gp(card, vbe, vbe - vce + h)
    _, _, qbc0 = gp(card, vbe, vbe - vce - h)
    cmu = (qbc1 - qbc0) / (2 * h)
    return dict(vbe=vbe, gm=gm, cpi=cpi, cmu=cmu, ft=gm / (2 * math.pi * (cpi + cmu)))


def lag(f_t_out, c_load):
    refl = 1 / (2 * math.pi * f_t_out * R_S)
    share = 0.0 if c_load is None else R_S / (R_S + 1 / (2 * math.pi * 7e6 * c_load))
    c_eq = C_MU_PAIR + refl * share
    f_os = F_T_DRV * C_NODE / c_eq
    return c_eq, f_os, math.degrees(math.atan(F_C / f_os))


def link_current(i_q, dv):
    """Crossover current after the link's excess voltage rises by dv: 2 V_T ln(I/I_q) + 2 R_O (I - I_q) = dv."""
    lo, hi = i_q, 10 * i_q
    for _ in range(200):
        i = 0.5 * (lo + hi)
        if 2 * VT * math.log(i / i_q) + 2 * R_O * (i - i_q) > dv:
            hi = i
        else:
            lo = i
    return i


def dc_line(v):
    v_dc, i_dc = MF.soa_line()
    return float(np.exp(np.interp(np.log(v), np.log(v_dc), np.log(i_dc))))


def main():
    res = {}
    for i_q in (0.050, 0.030):
        r = {}
        fts = {}
        for name, card in CARDS.items():
            d = f_t(card, i_q, V_CE_IDLE)
            fts[name] = d["ft"]
            print(f"I_q {i_q * 1e3:.0f} mA, {name}: V_BE {d['vbe']:.3f} V, g_m {d['gm']:.3f} S, C_pi {d['cpi'] * 1e9:.2f} nF, "
                  f"C_mu {d['cmu'] * 1e12:.1f} pF, f_T {d['ft'] / 1e6:.1f} MHz")
        f_out = 0.5 * (fts["MJE15034"] + fts["MJE15035"])
        r["f_t"] = fts
        r["f_t_mean"] = f_out
        r["reflected_pF"] = 1e12 / (2 * math.pi * f_out * R_S)
        r["lag"] = {}
        for lname, cl in LOADS.items():
            c_eq, f_os, lg = lag(f_out, cl)
            r["lag"][lname] = dict(c_eq_pF=c_eq * 1e12, f_os_MHz=f_os / 1e6, lag_deg=lg)
            print(f"   {lname}: C_eq {c_eq * 1e12:.1f} pF, f_os {f_os / 1e6:.1f} MHz, lag {lg:.1f} deg")
        r["r_out_idle"] = (VT / i_q + R_O) / 2
        r["r_out_half_038"] = R_O + VT / 0.38
        r["trim_pct_per_pct"] = 100 * 15.4e-3 / (2 * VT + 2 * i_q * R_O)
        r["g_th"] = 4e-3 / (2 * VT / i_q + 2 * R_O) * V_CE_IDLE * 3.0
        r["warm_crossover_mA"] = 1e3 * link_current(i_q, 0.144)
        r["idle_W"] = V_R * i_q
        hold = {}
        for v_out in (50.0, 100.0, 113.0):
            vce = V_R + v_out
            line = dc_line(vce)
            hold[f"{v_out:.0f} V"] = dict(vce=vce, line_mA=line * 1e3, ratio=i_q / line, ratio_60C=i_q / (DERATE_60C * line),
                                         power_W=i_q * vce)
        r["hold"] = hold
        print(f"   output resistance at idle {r['r_out_idle']:.3f} ohm (one half at 0.38 A: {r['r_out_half_038']:.3f} ohm); "
              f"trim {r['trim_pct_per_pct']:.1f} % per 1 % of R_B1; G_th {r['g_th']:.3f}; warm crossover "
              f"{r['warm_crossover_mA']:.0f} mA; idle {r['idle_W']:.1f} W per transistor")
        for k, h in hold.items():
            print(f"   DC hold at +{k}: {i_q * 1e3:.0f} mA at {h['vce']:.0f} V ({h['power_W']:.1f} W); DC line "
                  f"{h['line_mA']:.1f} mA; ratio {h['ratio']:.2f}, with the 60 C derating {h['ratio_60C']:.2f}")
        res[f"{i_q * 1e3:.0f} mA"] = r
    dv = 2 * VT * math.log(30 / 50) + 2 * R_O * (0.030 - 0.050)
    dvbb = dv / 0.80
    r_b1 = 2742 + dvbb * 1000 / 0.703
    print(f"R_B1 for 30 mA: the link falls by {-dv * 1e3:.1f} mV, V_BB by {-dvbb * 1e3:.1f} mV, R_B1 about {r_b1:.0f} ohm")
    print(f"I_q R_O = V_T at I_q = {VT / R_O * 1e3:.1f} mA")
    for t_c in (40.0, 50.0, 60.0):
        p = 220.0 * I_DRV
        print(f"driver in a DC hold at +100 V: {p:.2f} W at 220 V, junction {p * RTH_DRV:.0f} K above its case, "
              f"{t_c + p * RTH_DRV:.0f} C with a {t_c:.0f} C case")
    res["r_b1_30mA"] = r_b1
    res["driver_hold_W"] = 220.0 * I_DRV
    res["driver_rise_K"] = 220.0 * I_DRV * RTH_DRV
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")

    # figure: the DC hold's operating points against the DC line
    MF.style()
    C = MF.COLORS
    v_dc, i_dc = MF.soa_line()
    keep = (v_dc >= 80) & (v_dc <= 350)
    fig = plt.figure(figsize=(4.2 + 2.0, 3.24), constrained_layout=True)
    ax, nax = fig.subplots(1, 2, width_ratios=[4.2, 2.0])
    nax.axis("off")
    ax.loglog(v_dc[keep], 1e3 * i_dc[keep], color=C["neutral"], lw=1.5, label="DC line, case at 25 °C")
    ax.loglog(v_dc[keep], 1e3 * DERATE_60C * i_dc[keep], color=C["neutral"], lw=1.5, ls=MF.DASH,
              label="DC line, case at 60 °C")
    for i_q, color, marker in ((0.050, C["warm_accent"], "o"), (0.030, C["primary"], "s")):
        vs = [V_R + v for v in (50.0, 100.0, 113.0)]
        ax.loglog(vs, [1e3 * i_q] * 3, ls="none", marker=marker, ms=5, mfc="white", mew=1.3, color=color,
                  label=f"Idle current {i_q * 1e3:.0f} mA")
    ax.set_xlim(140, 330)
    ax.set_ylim(10, 300)
    ax.set_xticks([150, 170, 200, 220, 250, 300])
    ax.set_xticklabels(["150", "170", "200", "220", "250", "300"])
    ax.set_yticks([10, 20, 30, 50, 100, 200])
    ax.set_yticklabels(["10", "20", "30", "50", "100", "200"])
    ax.minorticks_off()
    ax.set_xlabel(r"$V_{CE}$ of the opposite output transistor (V)")
    ax.set_ylabel("Collector current (mA)")
    leg = nax.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.0, 1.0), borderaxespad=0.0,
                     borderpad=0.0, labelspacing=0.8)
    nax.annotate("Points at 170, 220 and 233 V:\noutput held at +50, +100\nand +113 V; DC line from\nthe MJE15034 data sheet,\nFig. 2",
                 xy=(0.0, 0.0), xycoords=leg, xytext=(0, -10), textcoords="offset points", ha="left", va="top",
                 linespacing=1.5)
    MF.export(fig, "fig39_dc_hold_soa")
    print("fig39 done")


if __name__ == "__main__":
    main()
