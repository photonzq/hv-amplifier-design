"""Numbers and figure of Section 5.19, the protection supervisor: how well slow, averaged signals estimate each output
transistor's dissipation, the two cases of the threshold, the averaging time, the sampled signals' scaling, the
random-instant alternative, and the operating points that a second-breakdown rule would see.

Model of the estimates (as in scripts_archive/supervisor_estimate_checks.py, which also searches random waveforms):
the output current i_o is split between the transistors as in class B, plus a constant idle current in both;
outi = v_L + R_S i_o; the load is a capacitor behind R_S.  Three quantities per transistor:
  true                 P_N = <(V_R - v_o - R_O i_N) i_N>,   P_P = <(V_R + v_o - R_O i_P) i_P>
  averaged voltage     (V_R - <v_o>) <i_N>,                  (V_R + <v_o>) <i_P>
  supply side          V_R <i_N>,                            V_R <i_P>
with the averages taken over a period when the drive is faster than the averaging.

fig34_supervisor_estimate   the larger estimate divided by the larger true dissipation against the duty of two-level
                            drive, for stack drive between 0 and 100 V and bipolar drive between -100 V and +100 V,
                            for both estimates, with the floors for two-level drive and for any waveform.

Results go to ../sim/results/supervisor_estimates.json.

Usage: python supervisor_estimates.py
"""
import json
import math

import matplotlib.pyplot as plt
import numpy as np

import hvamp_sim as H
import make_figures as MF

V_R, R_S, R_O, V_MAX, I_Q = 120.0, 47.0, 1.0, 113.0, 0.050
T_JMAX, R_THJC = 150.0, 2.5           # MJE15034, data sheet p. 2 (Section 5.13)
SIM_NPN, SIM_PNP = 14.4, 12.8         # Table A: full power into 300 pF at 2 MHz
I_LIM = 1.2
C_STACK = 650e-9                      # PC4QM (Section 5.16)
OUT = H.RESULTS / "supervisor_estimates.json"


def sine(v_a, c, f, i_q=0.0, n=400001):
    th = np.linspace(-math.pi, math.pi, n)[:-1]
    i_p = 2 * math.pi * f * c * v_a
    i_o = i_p * np.cos(th)
    v_o = v_a * np.sin(th) + R_S * i_o
    i_n = np.maximum(i_o, 0) + i_q
    i_pp = np.maximum(-i_o, 0) + i_q
    p_n = (V_R - v_o - R_O * i_n) * i_n
    true = (p_n.mean(), np.mean((V_R + v_o - R_O * i_pp) * i_pp))
    vbar = v_o.mean()
    est_v = ((V_R - vbar) * i_n.mean(), (V_R + vbar) * i_pp.mean())
    return dict(i_p=i_p, true=true, est_v=est_v, sigma_p=float(p_n.std()))


def piecewise(levels, currents, dwells, i_q=0.0, c=1e-9):
    """Cyclic waveform: dwell d_k at level L_k, then a transition to L_{k+1} at constant current I_k."""
    n = len(levels)
    t_tot = int_vo = e_n = e_p = q_n = q_p = 0.0
    for k in range(n):
        lk, lk1, d = levels[k], levels[(k + 1) % n], dwells[k]
        t_tot += d
        int_vo += lk * d
        e_n += (V_R - lk - R_O * i_q) * i_q * d
        e_p += (V_R + lk - R_O * i_q) * i_q * d
        dv = lk1 - lk
        if dv == 0:
            continue
        ik = currents[k]
        t = c * abs(dv) / ik
        s = 1.0 if dv > 0 else -1.0
        vo_mean = 0.5 * (lk + lk1) + s * R_S * ik
        t_tot += t
        int_vo += vo_mean * t
        if s > 0:
            i_n, i_p = ik + i_q, i_q
            q_n += ik * t
        else:
            i_n, i_p = i_q, ik + i_q
            q_p += ik * t
        e_n += (V_R - vo_mean - R_O * i_n) * i_n * t
        e_p += (V_R + vo_mean - R_O * i_p) * i_p * t
    vbar = int_vo / t_tot
    in_bar, ip_bar = q_n / t_tot + i_q, q_p / t_tot + i_q
    true = (e_n / t_tot, e_p / t_tot)
    est_v = ((V_R - vbar) * in_bar, (V_R + vbar) * ip_bar)
    est_s = (V_R * in_bar, V_R * ip_bar)
    return true, est_v, est_s, vbar


def two_level_ratios(v1, v2, duty, i_t=0.05):
    dw = 1e-3
    true, est_v, est_s, vbar = piecewise([v1, v2], [i_t, i_t], [dw * (1 - duty), dw * duty])
    return max(est_v) / max(true), max(est_s) / max(true), vbar


def dc_line(v):
    """MJE15034 DC safe-operating line at a 25 C case (data sheet Fig. 2, p. 2), as digitised for Figure 28 in
    make_figures.soa_line, interpolated on log-log axes."""
    v_dc, i_dc = MF.soa_line()
    return float(np.exp(np.interp(np.log(v), np.log(v_dc), np.log(i_dc))))


def stack_step(tau):
    """Full-scale falling step on the PC4QM, 100 V to 0 V at the 1.2 A limit, then the R_S C tail with outi held at
    0 V: the PNP's dissipation p(t), its energy, and the peak of the first-order average with time constant tau."""
    dt = 0.05e-6
    t_lim = C_STACK * (100.0 - I_LIM * R_S) / I_LIM
    tau_rc = R_S * C_STACK
    t = np.arange(0.0, t_lim + 12 * tau_rc, dt)
    lim = t < t_lim
    v_l = np.where(lim, 100.0 - I_LIM / C_STACK * t, (I_LIM * R_S) * np.exp(-(t - t_lim) / tau_rc))
    i = np.where(lim, I_LIM, v_l / R_S)
    v_o = np.where(lim, v_l - I_LIM * R_S, 0.0)
    p = (V_R + v_o - R_O * i) * i
    y = np.zeros_like(p)
    a = dt / tau
    for k in range(1, len(p)):
        y[k] = y[k - 1] + a * (p[k] - y[k - 1])
    e_rs = I_LIM ** 2 * R_S * (t_lim + tau_rc / 2)
    return dict(t_lim_us=t_lim * 1e6, energy_mJ=float(np.sum(p) * dt * 1e3), e_rs_mJ=e_rs * 1e3,
                peak_W=float(y.max()), v_ce0=float(V_R + 100.0 - I_LIM * (R_S + R_O)))


def short_power(v_cmd):
    i = v_cmd / R_S
    return i, i * (V_R - i * (R_S + R_O))


def command_for(p):
    """DC command into a short behind R_S at which the transistor dissipates p (lower root of Eq. (53))."""
    r = R_S + R_O
    i = (V_R - math.sqrt(V_R ** 2 - 4 * r * p)) / (2 * r)
    return i * R_S


def main():
    res = {}
    print("Full power into 300 pF at 2 MHz, class B")
    s = sine(100.0, 300e-12, 2e6)
    over = s["est_v"][0] - s["true"][0]
    print(f"   I_p {s['i_p']:.4f} A; true {s['true'][0]:.2f} W; estimate {s['est_v'][0]:.2f} W; over-reading "
          f"{over:.3f} W = (R_S + R_O) I_p^2/4 = {(R_S + R_O) * s['i_p'] ** 2 / 4:.3f} W; sigma of p {s['sigma_p']:.2f} W")
    print(f"   readings with the simulated dissipation: NPN {SIM_NPN + over:.2f} W, PNP {SIM_PNP + over:.2f} W; "
          f"warm NPN about {SIM_NPN + over + (SIM_NPN - s['true'][0]):.1f} W")
    q_full = 100.0 * s["i_p"] / 2
    s10 = sine(10.0, 3e-9, 2e6)
    print(f"   10 V into 3 nF: I_p {s10['i_p']:.4f} A, true {s10['true'][0]:.2f} W; load reactive power "
          f"{10.0 * s10['i_p'] / 2:.2f} var against {q_full:.2f} var at full power")
    res["sine"] = dict(i_p=s["i_p"], true=s["true"][0], estimate=s["est_v"][0], over=over, sigma_p=s["sigma_p"],
                       reading_npn=SIM_NPN + over, reading_pnp=SIM_PNP + over,
                       reading_npn_warm=SIM_NPN + over + (SIM_NPN - s["true"][0]),
                       q_full=q_full, q_10v=10.0 * s10["i_p"] / 2)

    print("A short behind R_S with a 40 V command")
    i40, p40 = short_power(40.0)
    v_o = i40 * R_S
    print(f"   I {i40:.3f} A, V_CE {V_R - i40 * (R_S + R_O):.1f} V, true {p40:.1f} W; averaged voltage "
          f"{(V_R - v_o) * i40:.1f} W; supply side {V_R * i40:.1f} W")
    res["short40"] = dict(i=i40, true=p40, est_v=(V_R - v_o) * i40, est_s=V_R * i40)

    print("A 1 kOhm load at +100 V DC, with the idle current")
    i_n = 0.1 + I_Q
    true_r = (V_R - 100.0 - R_O * i_n) * i_n
    print(f"   NPN carries {i_n:.2f} A: true {true_r:.2f} W, averaged voltage {(V_R - 100.0) * i_n:.2f} W, "
          f"supply side {V_R * i_n:.1f} W")
    res["resistive"] = dict(true=true_r, est_v=(V_R - 100.0) * i_n, est_s=V_R * i_n)

    print("Two-level drive, transitions at 50 mA, larger estimate / larger true")
    res["two_level"] = {}
    for name, (v1, v2) in (("stack", (0.0, 100.0)), ("bipolar", (-100.0, 100.0))):
        for duty in (0.05, 0.5, 0.95):
            rv, rs, vbar = two_level_ratios(v1, v2, duty)
            print(f"   {name} duty {duty}: averaged voltage {rv:.3f}, supply side {rs:.3f}")
            res["two_level"][f"{name} {duty}"] = dict(averaged=rv, supply=rs)
    floor_any = V_R / (V_R + V_MAX)
    floor_two = V_R / (V_R + V_MAX / 2)
    print(f"   floors: two-level {floor_two:.3f}, any waveform {floor_any:.3f}")
    res["floors"] = dict(two_level=floor_two, any=floor_any)

    print("Threshold cases")
    res["threshold"] = {}
    for name, r in (("any waveform", floor_any), ("two-level", floor_two)):
        ceil = {tc: r * (T_JMAX - tc) / R_THJC for tc in (40.0, 60.0, 80.0)}
        p_th = ceil[60.0]
        t75 = {tau: tau * math.log(75.0 / (75.0 - p_th)) * 1e3 for tau in (0.3e-3, 1e-3)}
        worst = p_th / floor_any
        print(f"   {name}: ceilings {', '.join(f'{v:.1f} W at {k:.0f} C' for k, v in ceil.items())}; "
              f"margin over the NPN reading {p_th - res['sine']['reading_npn']:.1f} W cold, "
              f"{p_th - res['sine']['reading_npn_warm']:.1f} W warm; 75 W short trips after "
              f"{t75[0.3e-3]:.3f} ms / {t75[1e-3]:.3f} ms; worst under-read case reaches {worst:.1f} W "
              f"({worst / ((T_JMAX - 60.0) / R_THJC):.2f} of the steady limit); budget per event "
              f"{p_th * 0.3:.1f} mJ / {p_th * 1.0:.1f} mJ")
        res["threshold"][name] = dict(ceilings=ceil, t75_ms=t75, worst=worst)
    print(f"   shorts left to the breakdown rule in the two-level case: commands {command_for(19.0):.1f} V "
          f"(19 W, the DC line) to {command_for(floor_two * 36.0):.1f} V ({floor_two * 36.0:.1f} W)")

    print("Full-scale falling step on the PC4QM")
    for tau in (0.3e-3, 1e-3):
        st = stack_step(tau)
        print(f"   tau {tau * 1e3:.1f} ms: t_lim {st['t_lim_us']:.1f} us, V_CE start {st['v_ce0']:.1f} V, energy "
              f"{st['energy_mJ']:.2f} mJ (R_S takes {st['e_rs_mJ']:.2f} mJ), peak of the average {st['peak_W']:.1f} W")
        res[f"stack_step_{tau * 1e3:.1f}ms"] = st
    q = C_STACK * 100.0
    print(f"   energy balance: falling {q * (V_R + 50.0) * 1e3 - st['e_rs_mJ']:.2f} mJ, rising "
          f"{q * (V_R - 50.0) * 1e3 - st['e_rs_mJ']:.2f} mJ")

    print("Sampled signals")
    print(f"   0.5 ohm shunt: {0.5 * 0.12 * 1e3:.0f} mV at 0.12 A, {0.5 * 1.2:.2f} V at 1.2 A, {0.5 * 1.2 ** 2:.2f} W")
    print(f"   second-order filter at 20 kHz: 2 MHz attenuated {(2e6 / 2e4) ** 2:.0f} times")

    print("Random-instant alternative")
    for fs in (0.1e6, 0.5e6):
        for tau in (0.3e-3, 1e-3):
            print(f"   f_s {fs / 1e6:.1f} MS/s, tau {tau * 1e3:.1f} ms: N_eff {2 * fs * tau:.0f}, "
                  f"sigma {s['sigma_p'] / math.sqrt(2 * fs * tau):.2f} W")
    dt_1w = math.asin(4.0 / (100.0 * s["i_p"])) / (2 * math.pi * 2e6)
    print(f"   skew for a 1 W error at full power: {dt_1w * 1e9:.1f} ns")

    print("Second breakdown: averaged and DC operating points against the DC line")
    for label, v, i in (("specified load, average", 120.0, s["i_p"] / math.pi),
                        ("short, 8 V command", V_R - 0.170 * 48, 0.170),
                        ("DC output +50 V, PNP idle", V_R + 50.0, I_Q),
                        ("DC output +100 V, PNP idle", V_R + 100.0, I_Q)):
        print(f"   {label}: {i * 1e3:.0f} mA at {v:.0f} V, DC line {dc_line(v) * 1e3:.0f} mA, ratio {i / dc_line(v):.2f}")
    print(f"   idle current on the line at 220 V: {dc_line(220.0) * 1e3:.0f} mA; 11 W at 220 V = {I_Q * 220:.1f} W")
    res["dc_hold"] = dict(line_220=dc_line(220.0), line_170=dc_line(170.0), line_120=dc_line(120.0))
    OUT.write_text(json.dumps(res, indent=1, default=float), encoding="utf-8", newline="\n")

    # figure: larger estimate / larger true against the duty
    MF.style()
    C = MF.COLORS
    duty = np.linspace(0.01, 0.99, 197)
    fig = plt.figure(figsize=(4.2 + 2.3, 3.24), constrained_layout=True)
    ax, nax = fig.subplots(1, 2, width_ratios=[4.2, 2.3])
    nax.axis("off")
    for name, (v1, v2), color, lab in (("stack", (0.0, 100.0), C["primary"], "Stack drive, 0 to 100 V"),
                                        ("bipolar", (-100.0, 100.0), C["warm_accent"], r"Bipolar drive, $\pm$100 V")):
        rv = np.array([two_level_ratios(v1, v2, d)[0] for d in duty])
        rs = np.array([two_level_ratios(v1, v2, d)[1] for d in duty])
        ax.plot(duty, rv, color=color, lw=1.5, label=f"{lab}:\naveraged output voltage")
        ax.plot(duty, rs, color=color, lw=1.5, ls=MF.DASH, label=f"{lab}:\nrail voltage only")
    ax.axhline(floor_two, color=C["neutral"], lw=1.0, ls=(0, (5, 2)), label="Floor for two-level drive")
    ax.axhline(floor_any, color=C["grey_accent"], lw=1.0, ls=(0, (5, 2, 1, 2)), label="Floor for any waveform")
    ax.axhline(1.0, color=C["annotation"], lw=0.6)
    ax.set_xlim(0, 1)
    ax.set_ylim(0.4, 1.9)
    ax.set_xlabel(r"Duty at the upper level, $D$")
    ax.set_ylabel("Larger estimate / larger true dissipation")
    leg = nax.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.0, 1.0), borderaxespad=0.0,
                     borderpad=0.0, labelspacing=0.8)
    nax.annotate("Transitions at 50 mA, faster\nthan the averaging; class-B split",
                 xy=(0.0, 0.0), xycoords=leg, xytext=(0, -10), textcoords="offset points", ha="left", va="top",
                 linespacing=1.5)
    MF.export(fig, "fig34_supervisor_estimate")
    print("fig34 done")


if __name__ == "__main__":
    main()
