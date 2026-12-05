"""The analytical pole plan of design A (note Section 3.5), built from each transistor's
small-signal parameters at the operating point, and compared with the simulated loop gain.

1. An operating point of design A prints g_m, C_pi and C_mu of every transistor that sets a pole.
2. From these (equation numbers of the note):
   C_node  = CC1 + CC2 + C_mu(Q11) + C_mu(Q12) + C_mu(Q13) + C_mu(Q14)        (Eq. 31, the integrator)
   G_m     = 2 g_m1 R_C / (R_EV + r_e9)                                      (Eq. 21)
   f_a1    = 1 / (2 pi (R_C || R_in9) C_a1),  C_a1 = C_mu(Q5) + C_pi(Q9)/(1 + g_m9 R_EV) + C_mu(Q9)
                                                                             (Eq. 33)
   f_T5, f_T11 = g_m / (2 pi (C_pi + C_mu))                                   (the cascodes' alpha)
   f_fb    = 1 / (2 pi (R_F || R_G) C_in), C_in = sum over Q2, Q4 of C_pi/(1 + g_m R_E) + C_mu
                                                                             (Eq. 25)
   C_eq    = C_mu(Q15) + C_mu(Q16) [+ 1/(2 pi f_T,out R_S) R_S/(R_S + X_L) with a load] (Eq. 35)
   R_neg(f)= -f_T,drv / (2 pi f^2 C_eq)    (Eq. 34, the drivers' input resistance driving C_eq)
   f_os    = f_T,drv C_node / C_eq          (Eq. 36, the output stage's effective pole at the node)
   T(f)    = beta(f) G_m(f) Z_node(f),  Z_node = 1/(1/R_node + 1/R_neg + j 2 pi f C_node)
3. The analytical T(f) is compared with the simulated loop gain of pole_budget.py (crossover,
   phase margin, lags) for 0 pF, 300 pF, 1 nF and 10 nF (Table E).  The analytical crossover and
   margin are read on a fine frequency grid; the simulated ones, as in the rest of the note, at the
   first sweep point where |T| < 1.  R_node (1.75 MOhm) is taken from node_impedance.py; it only
   sets the dominant pole's frequency (Eq. 32), not the crossover.
4. The trade-off of the compensation capacitors (Table F, Figure 7): the same analytical T with
   CC1 = CC2 from 0 to 6 pF, and the slew rate scaled from the simulated 2278 V/us of node bp at 3 pF (value_rationale_numbers.py) by
   1/C_node (Eq. 23).
Everything is saved for the figures in ../sim/results/pole_plan.json.

Runs one operating point (about a second).

Usage: python pole_plan.py
"""
import json
import math
import re

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
RS, RC, REV, RE, RF, RG, CC = 47.0, 100.0, 33.0, 100.0, 3900.0, 100.0, 3e-12
DEV = {"Q1": "q.x1.q1", "Q2": "q.x1.q2", "Q3": "q.x1.q3", "Q4": "q.x1.q4", "Q9": "q.x1.q9",
       "Q10": "q.x1.q10", "Q5": "q.x1.xq5.q1", "Q11": "q.x1.xq11.q1", "Q12": "q.x1.xq12.q1",
       "Q13": "q.x1.xq13.q1", "Q14": "q.x1.xq14.q1", "Q15": "q.x1.xq15.q1", "Q16": "q.x1.xq16.q1"}
LOADS = (0.0, 300e-12, 1e-9, 10e-9)
F_FINE = np.logspace(2, 9, 7001)     # the analytical crossover and margin are read on this grid


def small_signal(ng):
    body = H.bench("vfa", "mje15034", "VIN in 0 DC 0\n", RS, 300e-12, A)
    prints = " ".join(f"@{d}[{p}]" for d in DEV.values() for p in ("gm", "cpi", "cmu"))
    folder = H.RUNS / "pole_plan" / "op"
    H.run(ng, H.write(folder, H.deck("op small-signal", "mje15034", body, f"op\nprint {prints}"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    ss = {}
    for name, d in DEV.items():
        vals = {}
        for p in ("gm", "cpi", "cmu"):
            m = re.search(re.escape(f"@{d}[{p}]") + r"\s*=\s*([-+0-9.eE]+)", log)
            vals[p] = float(m.group(1)) if m else float("nan")
        vals["fT"] = vals["gm"] / (2 * math.pi * (vals["cpi"] + vals["cmu"]))
        ss[name] = vals
    return ss


def analytic(ss, cl):
    c_node = 2 * CC + sum(ss[q]["cmu"] for q in ("Q11", "Q12", "Q13", "Q14"))
    gm1 = 1 / (2 * (1 / ss["Q1"]["gm"] + RE))
    re9 = 1 / ss["Q9"]["gm"]
    gm_tot = 2 * gm1 * RC / (REV + re9)
    rin9 = (200 + 1) * (REV + re9)                       # 2N3906 card BF = 200
    c_a1 = ss["Q5"]["cmu"] + ss["Q9"]["cpi"] / (1 + ss["Q9"]["gm"] * REV) + ss["Q9"]["cmu"]
    f_a1 = 1 / (2 * math.pi * (RC * rin9 / (RC + rin9)) * c_a1)
    f_t5, f_t11 = ss["Q5"]["fT"], ss["Q11"]["fT"]
    c_in = sum(ss[q]["cpi"] / (1 + ss[q]["gm"] * RE) + ss[q]["cmu"] for q in ("Q2", "Q4"))
    f_fb = 1 / (2 * math.pi * (RF * RG / (RF + RG)) * c_in)
    f_t_drv = 0.5 * (ss["Q13"]["fT"] + ss["Q14"]["fT"])
    f_t_out = 0.5 * (ss["Q15"]["fT"] + ss["Q16"]["fT"])
    c_eq = ss["Q15"]["cmu"] + ss["Q16"]["cmu"]
    if cl > 0:
        # the output transistors reflect R_S + 1/(j w C_L): R_S becomes 1/(2 pi f_T R_S) in parallel
        # terms of capacitance once 1/(w C_L) is well below R_S near the crossover
        x_l = 1 / (2 * math.pi * 7e6 * cl)
        c_eq += (1 / (2 * math.pi * f_t_out * RS)) * (RS / (RS + x_l))
    return dict(c_node=c_node, gm1=gm1, gm_tot=gm_tot, f_a1=f_a1, f_t5=f_t5, f_t11=f_t11, c_in=c_in,
                f_fb=f_fb, f_t_drv=f_t_drv, f_t_out=f_t_out, c_eq=c_eq, f_os=f_t_drv * c_node / c_eq,
                beta=RG / (RF + RG))


def t_of_f(a, f, r_node):
    s = 2j * math.pi * f
    beta = a["beta"] / (1 + 1j * f / a["f_fb"])
    gm = a["gm_tot"] / ((1 + 1j * f / a["f_a1"]) * (1 + 1j * f / a["f_t5"]) * (1 + 1j * f / a["f_t11"]))
    r_neg = -a["f_t_drv"] / (2 * math.pi * f ** 2 * a["c_eq"])
    z = 1 / (1 / r_node + 1 / r_neg + s * a["c_node"])
    return beta * gm * z


def crossing(f, t):
    mag = np.abs(t)
    k = int(np.nonzero(mag < 1)[0][0])
    ph = np.degrees(np.unwrap(np.angle(t)))
    return float(f[k]), 180 + float(ph[k])


def main():
    models.prepare()
    ng = NgSpice()
    ss = small_signal(ng)
    print("small-signal parameters at the operating point:")
    for q, v in ss.items():
        print(f"   {q:4s} g_m {v['gm']*1e3:8.2f} mS  C_pi {v['cpi']*1e12:8.2f} pF  C_mu {v['cmu']*1e12:6.2f} pF  "
              f"f_T {v['fT']/1e6:7.1f} MHz")
    spice = json.loads((H.RESULTS / "pole_budget.json").read_text(encoding="utf-8"))
    nodez = json.loads((H.RESULTS / "node_impedance.json").read_text(encoding="utf-8"))
    r_node = 1 / nodez["0pF"]["G"][int(np.argmin(np.abs(np.array(nodez["0pF"]["f"]) - 1e3)))]
    out = dict(small_signal=ss, r_node=r_node, loads={})
    for cl in LOADS:
        a = analytic(ss, cl)
        key = f"A_{cl*1e12:g}pF"
        sp = spice["summary"][key]
        f = np.array(spice["curves"][key]["f"])
        t = t_of_f(a, f, r_node)
        fc, pm = crossing(F_FINE, t_of_f(a, F_FINE, r_node))
        lags = dict(a1=math.degrees(math.atan(fc / a["f_a1"])), q5=math.degrees(math.atan(fc / a["f_t5"])),
                    q11=math.degrees(math.atan(fc / a["f_t11"])), fb=math.degrees(math.atan(fc / a["f_fb"])),
                    os=math.degrees(math.atan(fc / a["f_os"])))
        f_est = a["beta"] * a["gm_tot"] / (2 * math.pi * a["c_node"])
        print(f"load {cl*1e12:g} pF: C_node {a['c_node']*1e12:.2f} pF, G_m {a['gm_tot']*1e3:.2f} mS, Eq. 22 crossover "
              f"{f_est/1e6:.2f} MHz; poles: a1 {a['f_a1']/1e6:.0f}, Q5 {a['f_t5']/1e6:.0f}, Q11 {a['f_t11']/1e6:.0f}, "
              f"feedback {a['f_fb']/1e6:.0f} MHz; C_eq {a['c_eq']*1e12:.1f} pF, f_os {a['f_os']/1e6:.1f} MHz")
        print(f"      analytic T: crossover {fc/1e6:.2f} MHz, PM {pm:.1f} deg (lags a1 {lags['a1']:.1f}, Q5 {lags['q5']:.1f}, "
              f"Q11 {lags['q11']:.1f}, feedback {lags['fb']:.1f}, output stage {lags['os']:.1f}); SPICE: crossover "
              f"{sp['f_c_MHz']:.2f} MHz, PM {sp['pm_deg']:.1f} deg")
        out["loads"][key] = dict(analytic={k: (v if not isinstance(v, float) else v) for k, v in a.items()},
                                 fc_MHz=fc / 1e6, pm=pm, lags=lags, f_est_MHz=f_est / 1e6,
                                 spice_fc_MHz=sp["f_c_MHz"], spice_pm=sp["pm_deg"],
                                 t_mag=np.abs(t).tolist(), t_ph=np.degrees(np.unwrap(np.angle(t))).tolist(),
                                 f=f.tolist())
    # the drivers' negative resistance against the measured node resistance
    for key, cl in (("0pF", 0.0), ("10000pF", 10e-9)):
        a = analytic(ss, cl)
        fz = np.array(nodez[key]["f"])
        g = np.array(nodez[key]["G"])
        for fx in (3e6, 7e6):
            j = int(np.argmin(np.abs(np.log(fz / fx))))
            print(f"node resistance at {fz[j]/1e6:.2f} MHz, {key}: SPICE {1/g[j]/1e3:.2f} kOhm, analytic "
                  f"{-a['f_t_drv']/(2*math.pi*fz[j]**2*a['c_eq'])/1e3:.2f} kOhm")
    # the compensation capacitors' trade-off: Eq. 22 crossover, Eq. 36 output-stage pole, Eq. 30 margin,
    # slew rate scaled from the simulated 2278 V/us of node bp at 3 pF (value_rationale_numbers.py) by 1/C_node (Eq. 23)
    print("compensation trade-off (analytical T of step 2, crossover and margin where |T| = 1):")
    base = analytic(ss, 0.0)
    c_mu = base["c_node"] - 2 * CC
    f = np.array(spice["curves"]["A_0pF"]["f"])
    trade = []
    for cc in np.arange(0.0, 6.01e-12, 0.25e-12):
        row = dict(cc_pF=cc * 1e12, c_node_pF=(2 * cc + c_mu) * 1e12)
        for tag, cl in (("0", 0.0), ("10n", 10e-9)):
            a = dict(analytic(ss, cl))
            a["c_node"] = 2 * cc + c_mu
            a["f_os"] = a["f_t_drv"] * a["c_node"] / a["c_eq"]
            t = t_of_f(a, F_FINE, r_node)
            fc, pm = crossing(F_FINE, t)
            row[f"fc_MHz_{tag}"], row[f"pm_{tag}"], row[f"f_os_MHz_{tag}"] = fc / 1e6, pm, a["f_os"] / 1e6
            row[f"t2_{tag}"] = float(np.interp(math.log10(2e6), np.log10(F_FINE), np.abs(t)))
        row["f_eq15_MHz"] = base["beta"] * base["gm_tot"] / (2 * math.pi * (2 * cc + c_mu)) / 1e6
        row["slew_V_us"] = 2278 * base["c_node"] / (2 * cc + c_mu)
        trade.append(row)
        if abs(round(cc * 1e12 / 1.5) * 1.5 - cc * 1e12) < 1e-6:
            print(f"   CC1 = CC2 = {cc*1e12:.1f} pF: C_node {row['c_node_pF']:.2f} pF, Eq. 22 {row['f_eq15_MHz']:.2f} MHz, "
                  f"crossover {row['fc_MHz_0']:.2f} / {row['fc_MHz_10n']:.2f} MHz, f_os {row['f_os_MHz_0']:.1f} / "
                  f"{row['f_os_MHz_10n']:.1f} MHz, margin {row['pm_0']:.1f} / {row['pm_10n']:.1f} deg (no load / 10 nF), "
                  f"|T(2 MHz)| {row['t2_0']:.2f}, slew {row['slew_V_us']:.0f} V/us")
    out["compensation_trade"] = trade
    # the dominant pole and the DC loop gain (Eq. 32), analytical and with the simulated node
    c_sim = nodez["0pF"]["C"][int(np.argmin(np.abs(np.array(nodez["0pF"]["f"]) - 1e3)))]
    gm_sim = nodez["0pF"]["gm_mag"][int(np.argmin(np.abs(np.array(nodez["0pF"]["f"]) - 1e3)))]
    out["f_d_Hz"] = 1 / (2 * math.pi * r_node * base["c_node"])
    print(f"dominant pole: analytical C_node {base['c_node']*1e12:.2f} pF -> {out['f_d_Hz']:.0f} Hz; simulated node "
          f"{c_sim*1e12:.2f} pF -> {1/(2*math.pi*r_node*c_sim):.0f} Hz; R_node {r_node/1e6:.3f} MOhm; "
          f"T_0 = beta G_m R_node = {base['beta']*base['gm_tot']*r_node:.0f} analytical, "
          f"{base['beta']*gm_sim*r_node:.0f} ({20*math.log10(base['beta']*gm_sim*r_node):.1f} dB) with the simulated "
          f"G_m {gm_sim*1e3:.2f} mS; Eq. 22 with the simulated node: "
          f"{base['beta']*gm_sim/(2*math.pi*c_sim)/1e6:.2f} MHz")
    with open(H.RESULTS / "pole_plan.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh)


if __name__ == "__main__":
    main()
