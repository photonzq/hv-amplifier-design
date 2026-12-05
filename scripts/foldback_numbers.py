"""Section 5.13: a delayed fold-back limit, in closed form (no simulation), and Figure 30 (fig41_foldback).

A second limiter transistor per side, QF1 and QF2, would take current from the node like QL1 and QL2 when a passive
network at its base exceeds its base-emitter voltage: a fraction of the output transistor's current, sensed across a
resistor, plus a fraction of its collector-emitter voltage, through a resistor from the rail, both low-passed by a
capacitor with time constant tau_f.  It holds the averaged current under the fold line
I_f(V) = (V_BE - k_V V) / k_I, while QL1 and QL2 keep capping the instantaneous current at 0.9-1.2 A.

Network (QF1's base B, emitter at outi): R_a from the sense resistor's far end to B, R_b from B to outi, R_c from B to
the rail, C_f from B to outi.  With G = 1/R_a + 1/R_b + 1/R_c,
  V_BE = (i R_sense / R_a + V_CE / R_c) / G,  so  k_I = R_sense / (R_a G),  k_V = 1 / (R_c G),  tau_f = C_f / G.

The averaged operating points (Section 5.19, sim/results/supervisor_estimates.json): the specified 2 MHz drive into
300 pF at 120 V with the averaged current that the supervisor reads cold and warm (16.1 W and 17.8 W at 120 V); a DC
output held at a rail, the idle current at 220 V.  Shorts behind R_S follow the load line V_CE = V_rail - I (R_S + R_O)
(Eq. (53)); full-scale steps into a large capacitor start at V_CE,0 of Eq. (57).  The MJE15034's DC and 100 ms lines
come from short_circuit_numbers.py.

Results go to ../sim/results/foldback_numbers.json.

Usage: python foldback_numbers.py
"""
import json
import math

import matplotlib.pyplot as plt
import numpy as np

import hvamp_sim as H
import make_figures as MF
import short_circuit_numbers as SC

OUT = H.RESULTS / "foldback_numbers.json"
V_R, R_O, I_LIM, V_P = SC.V_RAIL, SC.R_O, SC.I_LIM, SC.V_P
V_BE = 0.65          # V, QF's base-emitter voltage where it starts to take node current
TAU_F = 10e-6        # s, the network's time constant
T_PULSE, I_PULSE = 0.1e-6, 0.66   # the specified step into 300 pF: 0.66 A for less than 0.1 us (Section 5.13)
DERATE_60C = 0.86    # second-breakdown derating at a 60 C case (Section 5.13)


def dc_line(v):
    return SC.loglog(v, SC.MJE_DC)


def line_100ms(v):
    return SC.loglog(v, SC.MJE_100MS)


def fold_line(v, a, b):
    return a - b * v


def short_point(rs, a, b):
    """Where the short's load line I = (V_R - V)/(R_S + R_O) meets the fold line."""
    r = rs + R_O
    v = (V_R / r - a) / (1 / r - b)
    return v, (V_R - v) / r


def step_time(c, rs, a, b, n=4000):
    """A full-scale rising step (-V_P to +V_P) into c, the NPN's current at the fold line after the first tau_f
    (taken at the 1.2 A limit): load voltage v rises at I/c with V_CE = V_R - v - I (R_S + R_O)."""
    v, t, i_lim = -V_P, 0.0, I_LIM[1]
    t_fast = TAU_F
    v += i_lim * t_fast / c
    t += t_fast
    worst = 0.0
    dv = (V_P - v) / n
    for _ in range(n):
        vce = V_R - v - 0.0
        # solve I = a - b (V_R - v - I r) for I
        r = rs + R_O
        i = (a - b * (V_R - v)) / (1 - b * r)
        i = max(min(i, i_lim), 1e-4)
        vce = V_R - v - i * r
        worst = max(worst, i / dc_line(max(vce, 13.0)))
        t += c * dv / i
        v += dv
    return t, worst


def main():
    sup = json.loads((H.RESULTS / "supervisor_estimates.json").read_text(encoding="utf-8"))
    i_cold = sup["sine"]["reading_npn"] / V_R
    i_warm = sup["sine"]["reading_npn_warm"] / V_R
    res = dict(points={"full power cold": (V_R, i_cold), "full power warm": (V_R, i_warm),
                       "hold 50 mA": (220.0, 0.05), "hold 30 mA": (220.0, 0.03)})
    print(f"averaged points: full power {i_cold * 1e3:.1f} mA (cold), {i_warm * 1e3:.1f} mA (warm) at 120 V, DC line "
          f"{dc_line(120) * 1e3:.1f} mA ({i_cold / dc_line(120):.2f}/{i_warm / dc_line(120):.2f} of it); hold at 220 V, "
          f"DC line {dc_line(220) * 1e3:.1f} mA")

    # the fold line through 0.16 A at 120 V (8 % above the warm full-power point) and 0.06 A at 220 V (20 % above the
    # 50 mA idle at a rail hold); with 30 mA of idle the second point can drop to 0.036 A
    cases = {"50 mA idle": (0.16, 0.06), "30 mA idle": (0.16, 0.036)}
    for name, (i120, i220) in cases.items():
        b = (i120 - i220) / 100.0
        a = i120 + b * 120.0
        rec = dict(a=a, b=b, i_f_0=a)
        print(f"\nfold line ({name}): I_f = {a:.3f} A - {b * 1e3:.2f} mA/V x V; margin over the warm full-power point "
              f"{(i120 / i_warm - 1) * 100:.1f} %")
        for rs in (47.0, 10.0):
            v, i = short_point(rs, a, b)
            rec[f"short {rs:g}"] = dict(v=v, i=i, p=v * i, dc=i / dc_line(v), dc60=i / (DERATE_60C * dc_line(v)),
                                        ms100=i / line_100ms(v))
            print(f"   short behind {rs:g} ohm settles at {i * 1e3:.0f} mA, {v:.1f} V, {v * i:.1f} W: {i / dc_line(v):.2f} "
                  f"of the DC line ({i / (DERATE_60C * dc_line(v)):.2f} with the 60 C derating), "
                  f"{i / line_100ms(v):.2f} of the 100 ms line")
            vce0 = V_R + V_P - I_LIM[1] * (rs + R_O)
            t1, worst = step_time(1e-6, rs, a, b)
            rec[f"step {rs:g}"] = dict(vce0=vce0, i_fold_at_vce0=fold_line(vce0, a, b), t_1uF=t1, worst_dc_ratio=worst,
                                       t_fast_lim=1e-6 * (2 * V_P - I_LIM[1] * rs) / I_LIM[1])
            print(f"   full-scale step behind {rs:g} ohm: 1.2 A at {vce0:.0f} V for about {TAU_F * 1e6:.0f} us, then the "
                  f"fold line's {fold_line(vce0, a, b) * 1e3:.0f} mA there; into 1 uF it takes {t1 * 1e3:.2f} ms instead "
                  f"of {rec[f'step {rs:g}']['t_fast_lim'] * 1e3:.2f} ms, at worst {worst:.2f} of the DC line after the fold")
        res[name] = rec

    # the delay: what the specified pulses add to the averaged current, and the ripple at 2 MHz
    bump = I_PULSE * T_PULSE / TAU_F
    ripple = 1 / math.sqrt(1 + (2 * math.pi * 2e6 * TAU_F) ** 2)
    print(f"\ndelay tau_f = {TAU_F * 1e6:g} us: the 300 pF step adds {bump * 1e3:.1f} mA to the averaged current; "
          f"the 2 MHz ripple is attenuated to {ripple:.4f}")
    res["delay"] = dict(tau=TAU_F, step_bump=bump, ripple_2MHz=ripple)

    # the network: the averaged-current coefficient needed, against what a 1 ohm emitter resistor can give
    a, b = res["50 mA idle"]["a"], res["50 mA idle"]["b"]
    k_i = V_BE / a
    k_v = b * k_i
    print(f"network for the 50 mA line: k_I = V_BE/I_f(0) = {k_i:.2f} V/A, k_V = {k_v * 1e3:.2f} mV/V; a sense "
          f"resistor gives at most its own value in V/A, so R_O = 1 ohm cannot, and about {k_i:.1f} ohm or more is needed")
    # temperature: a V_BE-referenced threshold moves -2 mV/K; how far before the fold reaches the warm full-power point
    share_i = (0.16 * k_i) / V_BE
    dk = (0.16 - i_warm) * k_i / (2e-3)
    print(f"temperature: the current term is {share_i * 100:.0f} % of V_BE at 120 V; the window to the warm full-power "
          f"point closes after {dk:.0f} K of warming of QF at -2 mV/K")
    res["network"] = dict(k_i=k_i, k_v=k_v, kelvin_to_close=dk)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")

    # figure
    MF.style()
    C = MF.COLORS
    fig = plt.figure(figsize=(6.5, 3.3), constrained_layout=True)
    gs = fig.add_gridspec(1, 2, width_ratios=[4.0, 2.3])
    ax, lax = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    lax.axis("off")
    v = np.linspace(13.0, 240.0, 400)
    h = []
    h += ax.semilogy(v, [dc_line(x) for x in v], color=C["neutral"], lw=1.5, label="MJE15034, DC line (25 °C case)")
    h += ax.semilogy(v, [line_100ms(x) for x in v], color=C["neutral"], lw=1.5, ls=MF.DASH,
                     label="MJE15034, 100 ms line")
    a, b = res["50 mA idle"]["a"], res["50 mA idle"]["b"]
    vf = np.linspace(0.0, 240.0, 200)
    h += ax.semilogy(vf, fold_line(vf, a, b), color=C["primary"], lw=1.5, label="Fold line, averaged current")
    for rs, col in ((47.0, C["cool_accent"]), (10.0, C["warm_accent"])):
        vl = np.linspace(0.0, V_R, 200)
        h += ax.semilogy(vl, (V_R - vl) / (rs + R_O), color=col, lw=1.5, ls=(0, (5, 2, 1, 2)),
                         label=f"Short behind {rs:g} Ω, load line")
        pts = [(V_R - il * (rs + R_O), il) for il in I_LIM]
        ax.semilogy([p[0] for p in pts], [p[1] for p in pts], "o", color=col, ms=4, mfc="white", mew=1.2)
        vs, is_ = short_point(rs, a, b)
        ax.semilogy([vs], [is_], "o", color=col, ms=5)
        vce0 = V_R + V_P - I_LIM[1] * (rs + R_O)
        ax.annotate("", xy=(vce0, fold_line(vce0, a, b)), xytext=(vce0, I_LIM[1]),
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.0))
        ax.semilogy([vce0], [I_LIM[1]], "s", color=col, ms=4, mfc="white", mew=1.2)
    h += ax.semilogy([V_R, V_R], [i_cold, i_warm], "D", color=C["primary"], ms=4, mfc="white", mew=1.2,
                     label="2 MHz into 300 pF, averaged")
    h += ax.semilogy([220.0, 220.0], [0.05, 0.03], "v", color=C["purple_accent"], ms=4, mfc="white", mew=1.2,
                     label="Idle at a rail hold, 50 and 30 mA")
    ax.set_xlim(0, 240)
    ax.set_ylim(0.01, 3.0)
    ax.set_xlabel("Averaged collector-emitter voltage (V)")
    ax.set_ylabel("Averaged collector current (A)")
    from matplotlib.lines import Line2D
    extra = [Line2D([], [], color=C["neutral"], marker="o", ls="none", ms=4, mfc="white", mew=1.2),
             Line2D([], [], color=C["neutral"], marker="o", ls="none", ms=5),
             Line2D([], [], color=C["neutral"], marker="s", ls="none", ms=4, mfc="white", mew=1.2)]
    lax.legend(h + extra, [x.get_label() for x in h] + ["Short at the 0.9 and 1.2 A limit", "Short after the fold",
                                                        "Full-scale step at 1.2 A (arrow: fold)"],
               loc="upper left", bbox_to_anchor=(0.0, 1.0), borderaxespad=0.0, borderpad=0.0, handlelength=2.0)
    MF.export(fig, "fig41_foldback")
    print("fig41 done")


if __name__ == "__main__":
    main()
