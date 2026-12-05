"""Numbers and figure of Section 2.1: benchmark 2, a commercial two-channel 0-200 V piezo driver for laser locking,
against benchmark 1 (Section 2) and design A, without simulation.

Sources:
  Benchmark 2  its manual (revision of August 2025) and an application note from its maker on capacitive loads
             (March 2022), in refs/benchmark2/.  The manual: 0-200 V, +-200 mA, gains of 1 and 20, small-signal
             bandwidth above 1 MHz without load, large-signal bandwidth above 10 Hz for loads below 0.5 uF and not
             recommended above 20 Hz for amplitudes above 10 V, noise below 450 uV rms from 1 Hz to 100 kHz, and a
             single value of about 200 kHz at 1 nF.  The application note: the maximum bandwidth against the load
             capacitance in the full-bandwidth and current-limited modes, at 1 Vpp (gain 1) and 20 Vpp (gain 20), the
             -3 dB points taken at 0.71 Vpp and 14.2 Vpp, and which large-signal points ended in -3 dB roll-off, in the
             output op amp's thermal shutdown or in distortion.
  Benchmark 1  Section 2: +-130 V, 10 MHz typical, 1400 V/us, 300 mA continuous, about 200 ohm output resistance, and
             the -3 dB points read off its data sheet's plot at 50 Vpp (0.8 MHz at 1 nF ... 80 Hz at 10 uF).
  Design A   Table 5 (13.2 MHz without load, 11.0 MHz into 300 pF, 2200 V/us into 300 pF), R_S = 47 ohm, a current limit
             of about 0.9 A; the supervisor's estimate of Section 5.19 for a sustained sine about 0 V,
             P_hat = V_R I_p / pi (Eq. (122) with V_dc = 0), with I_p = 2 pi f C_L V_p (Eq. (2)), held at the two
             threshold cases of Table 48, which gives f = P_th / (2 V_R C_L V_p), capped by the slew rate through
             Eq. (1); the noise model of Section 5.16 (sim/results/positioning_noise.json).

Small-signal model of design A and benchmark 1: f = min(f_0, f_RC), with f_RC = 1/(2 pi R C_L) from Eq. (5), as in
Table 5 (an upper bound for benchmark 1).  A 20 Vpp sine follows the same curve for both, because the current at the
corner, V_p/(sqrt(2) R), stays below their current ratings.

fig40_benchmark2  Figure 1: (a) small-signal -3 dB bandwidth against load capacitance; (b) large-signal bandwidth:
                  20 Vpp, and the full range (200 Vpp for benchmark 2 and design A, 260 Vpp for benchmark 1).

Results go to ../sim/results/benchmark2_comparison.json.

Usage: python benchmark2_comparison.py
"""
import json
import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import hvamp_sim as H
import make_figures as MF

# benchmark 2's application note: C (nF), current limited small / large, full bandwidth small / large (Hz)
APP_NOTE = [
    (10, 360000, 358000, 1650000, 327000),
    (20, 180000, 176000, 961000, 178000),
    (50, 72000, 70000, 384000, 76000),
    (95, 36000, 35500, 160700, 890),
    (237, 14600, 25, 66700, 25),
    (475, 7400, 11, 34100, 11),
    (950, 3700, None, 17200, None),
    (1425, 2470, None, 11400, None),
    (2375, 1480, None, 6800, None),
    (4750, None, None, 3740, None),
]
FB_SHUTDOWN_NF = (10, 20, 50)   # full bandwidth, 20 Vpp: ended by the output op amp's thermal shutdown
V_P_LARGE = 10.0                # V, amplitude of the 20 Vpp test
V_P_3DB = 14.2 / 2              # V, its -3 dB amplitude
I_B2 = 0.200                    # A, benchmark 2's output current rating
V_R, R_S_A, F_A0, SR_A, V_P_A = 120.0, 47.0, 13.2e6, 2200e6, 100.0
P_TH = (18.5, 24.5)             # W, the two threshold cases of Table 48 (case at 60 C)
I_LIM_A = 0.9
R_S_B1, F_B1, SR_B1, V_P_B1, I_B1 = 200.0, 10e6, 1400e6, 130.0, 0.300
B1_READ = [(1e-9, 0.8e6), (10e-9, 80e3), (100e-9, 8e3), (1e-6, 0.8e3), (10e-6, 80.0)]
OUT = H.RESULTS / "benchmark2_comparison.json"


def small(c, r, f0):
    return min(f0, 1 / (2 * math.pi * r * c))


def full_range_a(c, p_th):
    return min(SR_A / (2 * math.pi * V_P_A), p_th / (2 * V_R * c * V_P_A))


def full_range_b1(c):
    return min(SR_B1 / (2 * math.pi * V_P_B1), I_B1 / (2 * math.pi * c * V_P_B1))


def current(f, c, vp):
    return 2 * math.pi * f * c * vp


def main():
    res = {}
    print("Benchmark 2, from its application note's table (Eq. (5) solved for R, Eq. (2) for the current)")
    r_fb, r_cl, i_cl, i_fb10, i_fb7, i_low = [], [], [], [], [], []
    for c_nf, cl_s, cl_l, fb_s, fb_l in APP_NOTE:
        c = c_nf * 1e-9
        line = f"   {c_nf:5d} nF:"
        if fb_s:
            r_fb.append(1 / (2 * math.pi * fb_s * c))
            line += f" full bandwidth R = {r_fb[-1]:5.2f} ohm;"
        if cl_s:
            r_cl.append(1 / (2 * math.pi * cl_s * c))
            line += f" current limited R = {r_cl[-1]:5.2f} ohm;"
        if cl_l and cl_l > 1000:
            i_cl.append(current(cl_l, c, V_P_3DB))
            line += f" 20 Vpp current limited {i_cl[-1] * 1e3:.0f} mA at the -3 dB amplitude;"
        if c_nf in FB_SHUTDOWN_NF:
            i_fb10.append(current(fb_l, c, V_P_LARGE))
            i_fb7.append(current(fb_l, c, V_P_3DB))
            line += f" 20 Vpp full bandwidth (shutdown) {i_fb7[-1] * 1e3:.0f}-{i_fb10[-1] * 1e3:.0f} mA;"
        if cl_l and cl_l < 100:
            i_low.append(current(cl_l, c, V_P_3DB))
            line += f" 20 Vpp at {cl_l} Hz: {i_low[-1] * 1e3:.2f} mA"
        print(line)
    print(f"   output resistance: full bandwidth {min(r_fb):.1f}-{max(r_fb):.1f} ohm, current limited "
          f"{min(r_cl):.1f}-{max(r_cl):.1f} ohm")
    print(f"   20 Vpp current limited, 10-95 nF: {min(i_cl) * 1e3:.0f}-{max(i_cl) * 1e3:.0f} mA at -3 dB; full bandwidth "
          f"10-50 nF: {min(i_fb7) * 1e3:.0f}-{max(i_fb7) * 1e3:.0f} mA at 7.1 V, {min(i_fb10) * 1e3:.0f}-"
          f"{max(i_fb10) * 1e3:.0f} mA at 10 V; 237 and 475 nF: {i_low[0] * 1e3:.2f} and {i_low[1] * 1e3:.2f} mA")
    fb_at_200ma = {c_nf: I_B2 / (2 * math.pi * c_nf * 1e-9 * V_P_LARGE) for c_nf in FB_SHUTDOWN_NF}
    print("   20 Vpp frequency that +-200 mA allows (Eq. (2)): "
          + ", ".join(f"{k} nF {v / 1e3:.1f} kHz" for k, v in fb_at_200ma.items()))
    corner_i = {"current limited": V_P_LARGE / (math.sqrt(2) * np.mean(r_cl)),
                "full bandwidth": V_P_LARGE / (math.sqrt(2) * np.mean(r_fb))}
    print(f"   current at the RC corner for 20 Vpp, V_p/(sqrt(2) R): current limited "
          f"{corner_i['current limited'] * 1e3:.0f} mA, full bandwidth {corner_i['full bandwidth'] * 1e3:.0f} mA")
    full_200ma = {c: I_B2 / (2 * math.pi * c * 100.0) for c in (1e-9, 10e-9, 0.5e-6)}
    print("   full range (100 V amplitude), frequency that +-200 mA alone would allow: "
          + ", ".join(f"{c * 1e9:g} nF {f / 1e3:.2f} kHz" for c, f in full_200ma.items()))
    res["benchmark2"] = dict(r_fb=[min(r_fb), max(r_fb)], r_cl=[min(r_cl), max(r_cl)],
                             i_cl_20vpp=[min(i_cl), max(i_cl)], i_fb_shutdown_7v1=[min(i_fb7), max(i_fb7)],
                             i_fb_shutdown_10v=[min(i_fb10), max(i_fb10)], i_237_475nF=i_low,
                             f_20vpp_at_200mA={str(k): v for k, v in fb_at_200ma.items()},
                             corner_current_20vpp=corner_i,
                             full_range_at_200mA={f"{c * 1e9:g} nF": f for c, f in full_200ma.items()},
                             small_1uF=dict(fb=17200 * 0.95, cl=3700 * 0.95))
    print(f"   at 1 uF by f ~ 1/C from 950 nF: full bandwidth {17200 * 0.95 / 1e3:.1f} kHz, current limited "
          f"{3700 * 0.95 / 1e3:.2f} kHz")

    # amplitude limits of the two modes, with the rounded resistances of the note (9.5 and 45 ohm): a sine of amplitude
    # V_p behind R drives I = V_p / sqrt(R^2 + (2 pi f C)^-2), which reaches I_max at
    # f_I = 1 / (2 pi C sqrt((V_p / I_max)^2 - R^2)), possible only for V_p > R I_max
    def f_lim(c, vpp, r):
        vp = vpp / 2
        return None if vp / I_B2 <= r else 1 / (2 * math.pi * c * math.sqrt((vp / I_B2) ** 2 - r ** 2))

    lim = {}
    print("Amplitude limits of the two modes at +-200 mA")
    for name, r in (("full bandwidth", 9.5), ("current limited", 45.0)):
        lim[name] = dict(r=r, never_above_below_vpp=2 * r * I_B2, at_corner_vpp=2 * math.sqrt(2) * r * I_B2)
        print(f"   {name}, R = {r:g} ohm: never above the rating below 2 R I_max = {2 * r * I_B2:.1f} Vpp; reaches it at "
              f"its RC corner at 2 sqrt(2) R I_max = {2 * math.sqrt(2) * r * I_B2:.1f} Vpp")
    c = 100e-9
    lim["100 nF"] = dict(corner=1 / (2 * math.pi * 9.5 * c), i_max_1vpp=0.5 / 9.5, f_10vpp=f_lim(c, 10, 9.5),
                         f_20vpp=f_lim(c, 20, 9.5))
    print(f"   100 nF, full bandwidth: corner {lim['100 nF']['corner'] / 1e3:.1f} kHz; 1 Vpp draws at most "
          f"{lim['100 nF']['i_max_1vpp'] * 1e3:.0f} mA; 10 Vpp reaches 0.2 A at {lim['100 nF']['f_10vpp'] / 1e3:.1f} kHz, "
          f"20 Vpp at {lim['100 nF']['f_20vpp'] / 1e3:.1f} kHz")
    f20 = {c_nf: f_lim(c_nf * 1e-9, 20, 9.5) for c_nf in FB_SHUTDOWN_NF}
    meas = {r[0]: r[4] for r in APP_NOTE}
    lim["f_20vpp_full_bandwidth"] = {str(k): v for k, v in f20.items()}
    print("   20 Vpp, full bandwidth: " + ", ".join(
        f"{k} nF {v / 1e3:.1f} kHz against the measured shutdown at {meas[k] / 1e3:g} kHz "
        f"({(meas[k] - v) / meas[k] * 100:.1f} % below)" for k, v in f20.items()))
    res["benchmark2_amplitude_limits"] = lim

    print("Small-signal -3 dB bandwidth, min(f0, f_RC)")
    for c in (300e-12, 1e-9, 10e-9, 1e-6):
        fa, fb = small(c, R_S_A, F_A0), small(c, R_S_B1, F_B1)
        print(f"   {c * 1e9:7.1f} nF: design A {fa / 1e3:9.1f} kHz; benchmark 1 {fb / 1e3:8.1f} kHz")
        res[f"small {c * 1e9:g} nF"] = dict(design_a=fa, benchmark1=fb)

    print("20 Vpp: design A and benchmark 1 follow their small-signal curves")
    ia = V_P_LARGE / (math.sqrt(2) * R_S_A)
    pa = V_R * ia / math.pi
    ib = V_P_LARGE / (math.sqrt(2) * R_S_B1)
    print(f"   design A at its corner: I_p = {ia * 1e3:.0f} mA (limit {I_LIM_A} A), P_hat = V_R I_p/pi = {pa:.2f} W; "
          f"benchmark 1 I_p = {ib * 1e3:.1f} mA (rating {I_B1 * 1e3:.0f} mA)")
    for c_nf in (10, 95, 237, 475):
        c = c_nf * 1e-9
        print(f"   {c_nf:4d} nF: design A {small(c, R_S_A, F_A0) / 1e3:7.2f} kHz; benchmark 1 "
              f"{small(c, R_S_B1, F_B1) / 1e3:7.2f} kHz")
        res[f"20vpp {c_nf} nF"] = dict(design_a=small(c, R_S_A, F_A0), benchmark1=small(c, R_S_B1, F_B1))
    res["20vpp_corner"] = dict(design_a_ip=ia, design_a_p=pa, benchmark1_ip=ib)

    print("Sustained sine at the full range")
    for c in (300e-12, 1e-9, 10e-9, 100e-9, 0.5e-6, 1e-6):
        fa = [full_range_a(c, p) for p in P_TH]
        fb = full_range_b1(c)
        fi = I_LIM_A / (2 * math.pi * c * V_P_A)
        line = (f"   {c * 1e9:7.1f} nF: design A {fa[0] / 1e3:9.3f}-{fa[1] / 1e3:9.3f} kHz (current limit "
                f"{fi / 1e3:9.1f} kHz); benchmark 1 {fb / 1e3:9.3f} kHz; design A / benchmark 1 "
                f"{fa[0] / fb:.2f}-{fa[1] / fb:.2f}")
        if c <= 0.5e-6:
            line += f"; against benchmark 2's 10-20 Hz: {fa[0] / 20:.3g} to {fa[1] / 10:.3g} times"
        print(line)
        res[f"full {c * 1e9:g} nF"] = dict(design_a=fa, benchmark1=fb, design_a_current=fi,
                                           ratio_to_benchmark2=[fa[0] / 20, fa[1] / 10])
    print(f"   design A slew cap {SR_A / (2 * math.pi * V_P_A) / 1e6:.2f} MHz; benchmark 1 slew cap "
          f"{SR_B1 / (2 * math.pi * V_P_B1) / 1e6:.2f} MHz")
    print(f"   design A, 18.5 W at 10 nF: {P_TH[0]} / (2 x {V_R:g} x 10 nF x {V_P_A:g}) = "
          f"{P_TH[0] / (2 * V_R * 10e-9 * V_P_A) / 1e3:.1f} kHz")

    # why design A is slower into large loads: its own R_S C_L pole, and what a smaller R_S would cost in the loop.
    # Pole plan of Section 3.5 (Table E): C_eq = C_mu15 + C_mu16 + R_S/(R_S + X_L) / (2 pi f_T,out R_S) (Eq. (35), X_L at
    # 7 MHz), f_os = f_T,drv C_node / C_eq (Eq. (36)), four front-end and feedback poles (Eq. (30)), margin
    # 90 deg - their lag - arctan(f_c/f_os); the rest of the loop falls as 1/f, with its unity-gain frequency f_u fitted to
    # Table E's analytical crossover with 10 nF behind 47 ohm (7.23 MHz)
    F_T_OUT, F_T_DRV, C_MU, C_NODE = 60.5e6, 153.7e6, 62.45e-12, 13.43e-12
    F_FE = (105e6, 152e6, 145e6, 137e6)

    def c_eq(rs, cl):
        xl = 1 / (2 * math.pi * 7e6 * cl) if cl else float("inf")
        return C_MU + (0.0 if not cl else rs / (rs + xl) / (2 * math.pi * F_T_OUT * rs))

    def mag(f, fu, fos):
        m = fu / f / math.sqrt(1 + (f / fos) ** 2)
        for fk in F_FE:
            m /= math.sqrt(1 + (f / fk) ** 2)
        return m

    def crossover(fu, fos):
        lo, hi = 1e6, 50e6
        for _ in range(100):
            mid = math.sqrt(lo * hi)
            lo, hi = (mid, hi) if mag(mid, fu, fos) > 1 else (lo, mid)
        return lo

    def margin(fc, fos):
        return 90 - sum(math.degrees(math.atan(fc / fk)) for fk in F_FE) - math.degrees(math.atan(fc / fos))

    fos_ref = F_T_DRV * C_NODE / c_eq(47.0, 10e-9)
    fu = 1.0 / mag(7.23e6, 1.0, fos_ref)   # mag is proportional to f_u; |T(7.23 MHz)| = 1 with 10 nF behind 47 ohm
    why = {"rs_ratio": 47.0 / 9.5, "c_where_rc_equals_f0": 1 / (2 * math.pi * 47.0 * F_A0)}
    print(f"Why design A is slower: R_S ratio 47/9.5 = {why['rs_ratio']:.2f}; R_S C_L corner below 13.2 MHz above "
          f"{why['c_where_rc_equals_f0'] * 1e12:.0f} pF")
    for cl, name in ((0.0, "none"), (300e-12, "300 pF"), (1e-9, "1 nF"), (10e-9, "10 nF")):
        fos = F_T_DRV * C_NODE / c_eq(47.0, cl)
        fc = crossover(fu, fos)
        print(f"   model check, 47 ohm, {name}: C_eq {c_eq(47.0, cl) * 1e12:.1f} pF, f_os {fos / 1e6:.1f} MHz, crossover "
              f"{fc / 1e6:.2f} MHz, margin {margin(fc, fos):.1f} deg (Table E: 7.59/7.46/7.35/7.23 MHz, "
              f"64.0/60.3/57.7/55.5 deg)")
    for rs in (47.0, 33.0, 10.0):
        fos = F_T_DRV * C_NODE / c_eq(rs, 10e-9)
        fc = crossover(fu, fos)
        why[f"rs {rs:g}"] = dict(reflected_bound=1 / (2 * math.pi * F_T_OUT * rs), c_eq_10nF=c_eq(rs, 10e-9),
                                 f_os_10nF=fos, crossover_10nF=fc, margin_10nF=margin(fc, fos))
        print(f"   R_S {rs:g} ohm: reflected bound {1 / (2 * math.pi * F_T_OUT * rs) * 1e12:.1f} pF; with 10 nF C_eq "
              f"{c_eq(rs, 10e-9) * 1e12:.1f} pF, f_os {fos / 1e6:.2f} MHz, crossover {fc / 1e6:.2f} MHz, output-stage "
              f"lag {math.degrees(math.atan(fc / fos)):.1f} deg, margin {margin(fc, fos):.1f} deg")
    # a slower loop for a smaller R_S: scaling the node capacitance by k scales f_u by 1/k (Eq. (22)), f_os by k
    # (Eq. (36)) and the slew rate by 1/k (Eq. (23)); smallest k that gives 10 ohm with 10 nF Table E's 55.5 deg again
    def margin_k(rs, cl, k):
        fos = k * F_T_DRV * C_NODE / c_eq(rs, cl)
        fc = crossover(fu / k, fos)
        return margin(fc, fos), fc
    k = 1.0
    while margin_k(10.0, 10e-9, k)[0] < 55.5:
        k += 0.01
    why["slower_loop_10ohm"] = dict(k=k, extra_node_pF=(k - 1) * C_NODE * 1e12, slew=2250 / k)
    print(f"   10 ohm with a slower loop: node capacitance x{k:.2f} (+{(k - 1) * C_NODE * 1e12:.1f} pF) restores 55.5 deg "
          f"with 10 nF; slew about {2250 / k:.0f} V/us (from 2250)")
    for cl, name in ((0.0, "none"), (300e-12, "300 pF"), (1e-9, "1 nF"), (10e-9, "10 nF"), (1e-6, "1 uF")):
        m, fc = margin_k(10.0, cl, k)
        why["slower_loop_10ohm"][name] = dict(margin=m, crossover=fc)
        print(f"      {name}: crossover {fc / 1e6:.2f} MHz, margin {m:.1f} deg")
    for p in P_TH:
        vp = p * math.pi * math.sqrt(2) * R_S_A / V_R
        why[f"corner_amplitude_{p:g}W"] = dict(vpp=2 * vp, i_p=vp / (math.sqrt(2) * R_S_A))
        print(f"   design A holds its RC corner while V_R I_p/pi <= {p} W: up to {2 * vp:.1f} Vpp "
              f"(I_p {vp / (math.sqrt(2) * R_S_A):.3f} A, limit {I_LIM_A} A)")
    bvd = json.loads((H.RESULTS / "positioning_noise.json").read_text(encoding="utf-8"))["bvd"]
    w_r = 1 / math.sqrt(bvd["Lm"] * bvd["Cm"])
    r_opt = 2 / (w_r * bvd["C0"] * math.sqrt(4 + bvd["Cm"] / bvd["C0"]))
    why["pc4qm_damping_optimum"] = dict(f_r=w_r / (2 * math.pi), r_opt=r_opt, approx=1 / (w_r * bvd["C0"]))
    print(f"   PC4QM damping optimum, Eq. (38): f_r {w_r / (2 * math.pi) / 1e3:.1f} kHz, C0 {bvd['C0'] * 1e9:.1f} nF, Cm "
          f"{bvd['Cm'] * 1e9:.1f} nF: {r_opt:.2f} ohm (approximation 1/(w_r C0) {1 / (w_r * bvd['C0']):.2f} ohm)")
    res["why_design_a_slower"] = why

    pn = json.loads((H.RESULTS / "positioning_noise.json").read_text(encoding="utf-8"))
    white = 40.0 ** 2 * pn["s_white_in"] * (1e5 - 1)
    print(f"   design A white density {math.sqrt(pn['s_white_in']) * 1e9:.2f} nV/rtHz at the input, "
          f"{40.0 * math.sqrt(pn['s_white_in']) * 1e9:.0f} nV/rtHz at the output")
    for g, a in pn["flicker"].items():
        flick = 40.0 ** 2 * a * math.log(1e5)
        tot = math.sqrt(white + flick)
        print(f"   design A output noise 1 Hz-100 kHz, 1/f slope {g}: white {math.sqrt(white) * 1e6:.1f} uV, 1/f "
              f"{math.sqrt(flick) * 1e6:.1f} uV, total {tot * 1e6:.1f} uV rms")
        res[f"noise_{g}"] = tot

    # design A with 10 ohm, simulated by low_rs_sim.py (Table 3, Figure 1), and its 20 Vpp limit: the R_S C_L corner
    # (with the simulated unloaded bandwidth) or the supervisor's threshold for a sustained 20 Vpp sine, whichever is lower
    low_path = H.RESULTS / "low_rs_sim.json"
    low = json.loads(low_path.read_text(encoding="utf-8")) if low_path.exists() else {}
    f0_10 = F_A0   # R_S does not change the unloaded bandwidth; the same 13.2 MHz as design A's curve (Table 5)

    def lim20_10(c, p_th):
        return min(small(c, 10.0, f0_10), p_th / (2 * V_R * c * V_P_LARGE))

    if low:
        print("Design A with 10 ohm, simulated (low_rs_sim.py)")
        for key in ("rs47", "rs10", "rs10_cc"):
            if key not in low:
                continue
            r = low[key]
            print(f"   {key} ({r['label']}): PM " + ", ".join(f"{k} {v['pm_deg']:.1f}" for k, v in r["loop"].items())
                  + " deg; GM min " + f"{min(v['gm_dB'] for v in r['loop'].values()):.1f} dB")
            print("      f3 " + ", ".join(f"{k} {v['f3_Hz'] / 1e3:.4g} kHz ({v['peak_dB']:.2f} dB peak)"
                                         for k, v in r["ac"].items()))
            print("      +-1 V step overshoot " + ", ".join(f"{k} {v['rise']['overshoot_pct']:.1f} %"
                                                          for k, v in r["small_step"].items())
                  + f"; slew {r['step']['0pF']['rise']['slew_V_per_us']:.0f}/{r['step']['0pF']['fall']['slew_V_per_us']:.0f}"
                  f" V/us; 2 MHz THD {r['sine2M']['0pF']['thd_pct']:.3f} % (0 pF), {r['sine2M']['300pF']['thd_pct']:.3f} %"
                  f" (300 pF), amplitude {r['sine2M']['300pF']['amp_out_V']:.1f} V")
        lim = {f"{c_nf} nF": [lim20_10(c_nf * 1e-9, p) for p in P_TH] for c_nf in (10, 95, 237)}
        print("   10 ohm, 20 Vpp, corner or threshold: " + ", ".join(
            f"{k} {v[0] / 1e3:.1f}-{v[1] / 1e3:.1f} kHz" for k, v in lim.items()))
        for p in P_TH:
            vp = p * math.pi * math.sqrt(2) * 10.0 / V_R
            print(f"   10 ohm holds its corner up to {2 * vp:.1f} Vpp at {p} W (I_p {vp / (math.sqrt(2) * 10):.3f} A)")
        res["low_rs"] = dict(f0_10=f0_10, lim_20vpp=lim)

    # what 10 ohm does to the protection of Section 5.13: the short behind R_S (Eqs. (53)-(56)) and the full-scale step
    # into a large capacitor (Eq. (57)), with the data of short_circuit_numbers.py (MJE15034 DC and 100 ms lines,
    # transient thermal impedance) and Section 5.19's threshold cases
    import short_circuit_numbers as SC
    safety = {}
    print("Protection with R_S = 47 ohm and 10 ohm (Section 5.13)")
    p0 = {47.0: 14.4, 10.0: low["rs10"]["sine2M"]["300pF"]["p_out_npn_W"] if "rs10" in low else 14.4}
    for rs in (47.0, 10.0):
        r_tot = rs + SC.R_O
        d = dict(i_star=SC.V_RAIL / (2 * r_tot), onset_cmd=SC.V_ONSET / SC.R_O * rs, short={}, step={})
        for il in SC.I_LIM:
            i = min(il, d["i_star"])
            vce = SC.V_RAIL - i * r_tot
            p = i * vce
            z_need = (SC.T_JMAX - 60.0 - p0[rs] * 2.5) / (p - p0[rs])
            t150 = SC.inv_loglog(z_need, SC.MJE_Z)
            trips = {f"tau {tau * 1e3:g} ms, {pth} W": tau * math.log(p / (p - pth)) for tau in (0.3e-3, 1e-3)
                     for pth in P_TH}
            d["short"][str(il)] = dict(i=i, vce=vce, p=p, p_rs=i * i * rs, dc_ratio=i / SC.loglog(vce, SC.MJE_DC),
                                       ms100_ratio=i / SC.loglog(vce, SC.MJE_100MS), t_150C=t150, trips=trips,
                                       energy_mJ={k: p * t * 1e3 for k, t in trips.items()})
            print(f"   R_S {rs:g} ohm, limit {il} A: short {i:.2f} A at {vce:.1f} V = {p:.1f} W (R_S {i * i * rs:.1f} W), "
                  f"{i / SC.loglog(vce, SC.MJE_DC):.1f}x the DC line, {i / SC.loglog(vce, SC.MJE_100MS):.2f}x the 100 ms "
                  f"line; 150 C after {t150 * 1e3:.1f} ms; trips " + ", ".join(
                      f"{k}: {t * 1e3:.3f} ms ({p * t * 1e3:.1f} mJ)" for k, t in trips.items()))
        il = 1.2
        vce0 = SC.V_RAIL + SC.V_P - il * r_tot
        p_end = il * (SC.V_RAIL - SC.V_P - il * SC.R_O)
        t_per_uf = 1e-6 * (2 * SC.V_P - il * rs) / il
        d["step"] = dict(vce0=vce0, p_start=il * vce0, p_end=p_end, p_mean=(il * vce0 + p_end) / 2,
                         t_lim_per_uF=t_per_uf, c_for_0p1ms=1e-4 / t_per_uf * 1e-6,
                         i_dc=SC.loglog(vce0, SC.MJE_DC), i_100ms=SC.loglog(vce0, SC.MJE_100MS))
        for sr, name in ((2200e6, "design A's slew"), (1680e6, "5.6 pF slew")):
            i300 = 300e-12 * sr
            d["step"][f"300 pF at {name}"] = dict(i=i300, vce=SC.V_RAIL + SC.V_P - i300 * r_tot)
        print(f"   R_S {rs:g} ohm: limiter from a {d['onset_cmd']:.1f} V command; full-scale step at 1.2 A starts at "
              f"{vce0:.1f} V and {il * vce0:.0f} W, mean {(il * vce0 + p_end) / 2:.0f} W, {t_per_uf * 1e6:.0f} us per uF "
              f"(0.1 ms at {1e-4 / t_per_uf:.2f} uF); lines at that V_CE: DC {SC.loglog(vce0, SC.MJE_DC):.3f} A, "
              f"100 ms {SC.loglog(vce0, SC.MJE_100MS):.3f} A; 300 pF step: " + ", ".join(
                  f"{v['i']:.2f} A at {v['vce']:.1f} V (at {k.split(' at ', 1)[1]})" for k, v in d["step"].items() if k.startswith("300")))
        safety[f"{rs:g}"] = d
    res["protection_47_vs_10"] = safety
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")

    # figure
    MF.style()
    C = MF.COLORS
    dashdot = (0, (5, 2, 1, 2))
    c_axis = np.logspace(np.log10(100e-12), np.log10(10e-6), 400)
    c_nf = c_axis * 1e9
    fig = plt.figure(figsize=(6.5, 4.75), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[2.75, 1.65])
    ax_a, ax_b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    leg_a, leg_b = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    for ax in (leg_a, leg_b):
        ax.axis("off")
    mk = dict(ms=4, mfc="white", mew=1.2, ls="none")
    mkc = dict(mk, clip_on=False)

    # (a) small signal
    ax_a.loglog(c_nf, [small(c, R_S_A, F_A0) for c in c_axis], color=C["primary"], lw=1.5)
    ax_a.loglog([0.3], [11.0e6], "o", color=C["primary"], **mk)
    ax_a.loglog(c_nf, [small(c, R_S_B1, F_B1) for c in c_axis], color=C["neutral"], lw=1.5, ls=MF.DASH)
    ax_a.loglog([c * 1e9 for c, _ in B1_READ], [f for _, f in B1_READ], "^", color=C["neutral"], **mkc)
    ax_a.loglog([r[0] for r in APP_NOTE if r[3]], [r[3] for r in APP_NOTE if r[3]], "s", color=C["warm_accent"], **mk)
    ax_a.loglog([r[0] for r in APP_NOTE if r[1]], [r[1] for r in APP_NOTE if r[1]], "D", color=C["cool_accent"], **mk)
    ax_a.loglog([1.0], [200e3], "x", color=C["warm_accent"], ms=6, mew=1.5, ls="none")
    if low:
        sim47 = [(float(k[:-2]) / 1e3, v["f3_Hz"]) for k, v in low["rs47"]["ac"].items() if k != "0pF"]
        ax_a.loglog([c for c, _ in sim47], [f for _, f in sim47], "o", color=C["primary"], **mkc)
        ax_a.loglog(c_nf, [small(c, 10.0, f0_10) for c in c_axis], color=C["purple_accent"], lw=1.5)
        for key, marker in (("rs10", "v"), ("rs10_cc", "h")):
            pts = [(float(k[:-2]) / 1e3, v["f3_Hz"]) for k, v in low[key]["ac"].items() if k != "0pF"]
            ax_a.loglog([c for c, _ in pts], [f for _, f in pts], marker, color=C["purple_accent"], **mkc)
    ax_a.set_ylim(30, 3e7)
    ax_a.set_ylabel("Small-signal bandwidth (Hz)")
    hand_a = [
        (Line2D([], [], color=C["primary"], lw=1.5), "Design A: 13.2 MHz, 47 Ω (Eq. (5))"),
        (Line2D([], [], color=C["primary"], marker="o", **mk), "Design A, simulated"),
        (Line2D([], [], color=C["neutral"], lw=1.5, ls=MF.DASH), "Benchmark 1: 10 MHz, 200 Ω (Eq. (5))"),
        (Line2D([], [], color=C["neutral"], marker="^", **mk), "Benchmark 1, data sheet, 50 Vpp"),
        (Line2D([], [], color=C["warm_accent"], marker="s", **mk), "Benchmark 2, full bandwidth, 1 Vpp"),
        (Line2D([], [], color=C["cool_accent"], marker="D", **mk), "Benchmark 2, current limited, 1 Vpp"),
        (Line2D([], [], color=C["warm_accent"], marker="x", ms=6, mew=1.5, ls="none"), "Benchmark 2, its manual"),
    ]
    if low:
        hand_a[2:2] = [
            (Line2D([], [], color=C["purple_accent"], lw=1.5), "Design A with 10 Ω (Eq. (5))"),
            (Line2D([], [], color=C["purple_accent"], marker="v", **mk), "Design A with 10 Ω, 3 pF, simulated"),
            (Line2D([], [], color=C["purple_accent"], marker="h", **mk), "Design A with 10 Ω, 5.6 pF, simulated"),
        ]

    # (b) large signal
    lo = [full_range_a(c, P_TH[0]) for c in c_axis]
    hi = [full_range_a(c, P_TH[1]) for c in c_axis]
    ax_b.fill_between(c_nf, lo, hi, color=C["primary"], alpha=0.25, lw=0)
    ax_b.loglog(c_nf, hi, color=C["primary"], lw=1.5)
    ax_b.loglog(c_nf, lo, color=C["primary"], lw=1.5)
    ax_b.loglog(c_nf, [small(c, R_S_A, F_A0) for c in c_axis], color=C["primary"], lw=1.5, ls=dashdot)
    ax_b.loglog(c_nf, [full_range_b1(c) for c in c_axis], color=C["neutral"], lw=1.5, ls=MF.DASH)
    sl = c_axis <= 0.5e-6
    ax_b.fill_between(c_nf[sl], 10, 20, color=C["warm_accent"], alpha=0.35, lw=0)
    ax_b.loglog([r[0] for r in APP_NOTE if r[2]], [r[2] for r in APP_NOTE if r[2]], "D", color=C["cool_accent"], **mk)
    ax_b.loglog([r[0] for r in APP_NOTE if r[4]], [r[4] for r in APP_NOTE if r[4]], "s", color=C["warm_accent"], **mk)
    if low:
        lo10 = [lim20_10(c, P_TH[0]) for c in c_axis]
        hi10 = [lim20_10(c, P_TH[1]) for c in c_axis]
        ax_b.fill_between(c_nf, lo10, hi10, color=C["purple_accent"], alpha=0.25, lw=0)
        ax_b.loglog(c_nf, lo10, color=C["purple_accent"], lw=1.5, ls=dashdot)
        ax_b.loglog(c_nf, hi10, color=C["purple_accent"], lw=1.5, ls=dashdot)
    ax_b.set_ylim(3, 3e7)
    ax_b.set_ylabel("Large-signal bandwidth (Hz)")
    hand_b = [
        (Patch(facecolor=C["primary"], alpha=0.25, edgecolor=C["primary"], lw=1.5),
         "Design A, 200 Vpp, 18.5–24.5 W"),
        (Line2D([], [], color=C["primary"], lw=1.5, ls=dashdot), "Design A, 20 Vpp"),
        (Line2D([], [], color=C["neutral"], lw=1.5, ls=MF.DASH), "Benchmark 1, 260 Vpp, 300 mA"),
        (Patch(facecolor=C["warm_accent"], alpha=0.35, lw=0), "Benchmark 2, 200 Vpp, rated 10–20 Hz"),
        (Line2D([], [], color=C["cool_accent"], marker="D", **mk), "Benchmark 2, current limited, 20 Vpp"),
        (Line2D([], [], color=C["warm_accent"], marker="s", **mk), "Benchmark 2, full bandwidth, 20 Vpp"),
    ]
    if low:
        hand_b[2:2] = [(Patch(facecolor=C["purple_accent"], alpha=0.25, edgecolor=C["purple_accent"], lw=1.5,
                              ls=dashdot), "Design A with 10 Ω, 20 Vpp, 18.5–24.5 W")]

    for ax, tag in ((ax_a, "(a)"), (ax_b, "(b)")):
        ax.set_xlim(0.1, 1e4)
        ax.set_xlabel("Load capacitance (nF)")
        ax.set_xticks([0.1, 1, 10, 100, 1000, 10000])
        ax.set_xticklabels(["0.1", "1", "10", "100", "1000", "10 000"])
        ax.text(0.96, 0.95, tag, transform=ax.transAxes, ha="right", va="top")
    for lax, hands, title in ((leg_a, hand_a, "(a) Small signal"), (leg_b, hand_b, "(b) Large signal")):
        lax.legend([h for h, _ in hands], [lab for _, lab in hands], title=title, loc="upper left",
                   bbox_to_anchor=(0.0, 1.0), borderaxespad=0.0, borderpad=0.0, handlelength=2.2,
                   alignment="left", title_fontsize=MF.FONT_SIZE)
    MF.export(fig, "fig40_benchmark2")
    print("fig40 done")


if __name__ == "__main__":
    main()
