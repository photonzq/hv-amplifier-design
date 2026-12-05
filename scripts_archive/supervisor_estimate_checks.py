"""Checks of the slow dissipation estimates planned for the protection supervisor, against the true dissipation of
each output transistor, for periodic drive faster than the averaging window (the averages are then averages over
one period).

  true                 P_N = <(V_R - v_o - R_O i_N) i_N>,      P_P = <(V_R + v_o - R_O i_P) i_P>
  averaged voltage     P_N ~ (V_R - <v_o>) <i_N>,               P_P ~ (V_R + <v_o>) <i_P>
  supply side          P_N ~ V_R <i_N>,                         P_P ~ V_R <i_P>

Model: the output current i_o is split between the transistors as in class B (each carries one sign), plus a
constant idle current I_q in both; outi = v_L + R_S i_o; the load is a capacitor (no DC path).  The sine is
integrated on a fine grid; the other waveforms are piecewise linear, with transitions at constant current, and their
integrals are exact sums over the segments.

Checks, each printing value, reference, error:
  1. full power into 300 pF at 2 MHz, against the closed forms V_R I_p/pi - (R_S + R_O) I_p^2/4 (true) and
     V_R I_p/pi (both estimates);
  2. two-level drive between V_1 and V_2, against the closed form of the ratio;
  3. the smallest ratio of the larger estimate to the larger true dissipation, over random waveforms and over a
     constructed extreme family, against the floor V_R/(V_R + V_max);
  4. the same for each transistor with the supply-side estimate, which needs no rule over the two.
Then the numbers of the threshold.

Usage: python supervisor_estimate_checks.py
"""
import math

import numpy as np

V_R, R_S, R_O, V_MAX = 120.0, 47.0, 1.0, 113.0
FLOOR = V_R / (V_R + V_MAX)


def check(name, value, ref, tol):
    err = value - ref
    ok = abs(err) <= tol
    print(f"  {'ok ' if ok else 'BAD'} {name}: value {value:.4f}, reference {ref:.4f}, error {err:+.2e}, "
          f"tolerance {tol:.1e}")
    return ok


def sine(v_a, c, f, i_q=0.0, n=200001):
    th = np.linspace(-math.pi, math.pi, n)[:-1]
    i_p = 2 * math.pi * f * c * v_a
    i_o = i_p * np.cos(th)
    v_o = v_a * np.sin(th) + R_S * i_o
    i_n = np.maximum(i_o, 0) + i_q
    i_pp = np.maximum(-i_o, 0) + i_q
    true = (np.mean((V_R - v_o - R_O * i_n) * i_n), np.mean((V_R + v_o - R_O * i_pp) * i_pp))
    vbar = np.mean(v_o)
    est_v = ((V_R - vbar) * np.mean(i_n), (V_R + vbar) * np.mean(i_pp))
    est_s = (V_R * np.mean(i_n), V_R * np.mean(i_pp))
    return i_p, true, est_v, est_s


def piecewise(levels, currents, dwells, i_q=0.0, c=1e-9):
    """Cyclic waveform: dwell d_k at level L_k, then a transition to L_{k+1} at current I_k (A)."""
    n = len(levels)
    t_tot = 0.0
    int_vo = 0.0
    e_n = e_p = 0.0
    q_n = q_p = 0.0
    for k in range(n):
        lk, lk1 = levels[k], levels[(k + 1) % n]
        d = dwells[k]
        # dwell: only the idle current flows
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
    in_bar = q_n / t_tot + i_q
    ip_bar = q_p / t_tot + i_q
    true = (e_n / t_tot, e_p / t_tot)
    est_v = ((V_R - vbar) * in_bar, (V_R + vbar) * ip_bar)
    est_s = (V_R * in_bar, V_R * ip_bar)
    return true, est_v, est_s, vbar


def ratios(true, est_v, est_s):
    r_v = max(est_v) / max(true)
    r_s = min(est_s[0] / true[0], est_s[1] / true[1])
    return r_v, r_s


def main():
    print("1. Full power into 300 pF at 2 MHz (class B, no idle current)")
    i_p, true, est_v, est_s = sine(100.0, 300e-12, 2e6)
    ref_true = V_R * i_p / math.pi - (R_S + R_O) * i_p ** 2 / 4
    ref_est = V_R * i_p / math.pi
    check("I_p (A)", i_p, 0.37699, 1e-4)
    check("true, NPN (W)", true[0], ref_true, 1e-3)
    check("true, PNP (W)", true[1], ref_true, 1e-3)
    check("averaged-voltage estimate, NPN (W)", est_v[0], ref_est, 1e-3)
    check("supply-side estimate, NPN (W)", est_s[0], ref_est, 1e-3)
    print(f"     over-reading R_S I_p^2/4 = {R_S * i_p ** 2 / 4:.3f} W; with the idle current of 50 mA:")
    _, true_q, est_vq, _ = sine(100.0, 300e-12, 2e6, i_q=0.050)
    print(f"     true {true_q[0]:.2f} W, estimate {est_vq[0]:.2f} W, difference {est_vq[0] - true_q[0]:.3f} W")

    print("2. Two-level drive at constant transition current, against the closed form")
    for (v1, v2, i_t) in ((0.0, 100.0, 0.05), (0.0, 100.0, 0.5), (-100.0, 100.0, 0.05)):
        for duty in (0.05, 0.5, 0.95):
            # dwell at v1 for (1 - duty) and at v2 for duty of the dwell time; transitions short
            dw = 1e-3
            true, est_v, est_s, vbar = piecewise([v1, v2], [i_t, i_t], [dw * (1 - duty), dw * duty])
            q = 1e-9 * (v2 - v1)
            mid = 0.5 * (v1 + v2)
            t_tot = dw + 2 * q / i_t
            ref_n = q * (V_R - mid - (R_S + R_O) * i_t) / t_tot
            ref_p = q * (V_R + mid - (R_S + R_O) * i_t) / t_tot
            check(f"{v1:+.0f}/{v2:+.0f} V, {i_t} A, duty {duty}: true NPN (mW)", 1e3 * true[0], 1e3 * ref_n, 1e-6)
            check(f"{v1:+.0f}/{v2:+.0f} V, {i_t} A, duty {duty}: true PNP (mW)", 1e3 * true[1], 1e3 * ref_p, 1e-6)
            r_v, r_s = ratios(true, est_v, est_s)
            print(f"     larger estimate / larger true: averaged voltage {r_v:.3f}, "
                  f"supply side (worse transistor) {r_s:.3f}; <v_o> = {vbar:+.1f} V")
    print("   two-level floor (0 to 113 V, duty -> 0, small current): "
          f"{(V_R + 0) / (V_R + 56.5):.3f}")

    print("3. Smallest ratio over random waveforms (no idle current, the worst case)")
    rng = np.random.default_rng(1)
    worst_v = worst_s = 9.0
    for _ in range(200000):
        n = rng.integers(2, 7)
        levels = rng.uniform(-V_MAX * 0.98, V_MAX * 0.98, n)
        head = V_MAX - np.maximum(np.abs(levels), np.abs(np.roll(levels, -1)))
        i_max = np.clip(head / R_S, 1e-3, 1.2)
        currents = rng.uniform(0.001, 1.0, n) * i_max
        dwells = rng.exponential(1e-6, n) * (rng.random(n) < 0.7)
        true, est_v, est_s, _ = piecewise(list(levels), list(currents), list(dwells))
        if min(true) <= 0:
            continue
        r_v, r_s = ratios(true, est_v, est_s)
        worst_v, worst_s = min(worst_v, r_v), min(worst_s, r_s)
    check("random: smallest averaged-voltage ratio >= floor", worst_v, max(worst_v, FLOOR), 1e-12)
    check("random: smallest supply-side ratio >= floor", worst_s, max(worst_s, FLOOR), 1e-12)
    print(f"     smallest found: averaged voltage {worst_v:.3f}, supply side {worst_s:.3f}; floor {FLOOR:.3f}")
    print("   constructed extreme: long dwell near -113 V, many small fast cycles near +113 V")
    for cycles, top in ((10, 100.0), (100, 108.0), (1000, 112.0)):
        lv, cu, dw = [-112.0], [0.001], [0.0]
        for _ in range(cycles):
            lv += [top, 112.9]
            cu += [0.001, 0.001]
            dw += [0.0, 0.0]
        # time at the bottom equal to the time spent near the top, so that <v_o> is close to zero
        true, est_v, est_s, vbar = piecewise(lv, cu, dw)
        t_top = sum(1e-9 * abs(b - a) / 0.001 for a, b in zip(lv[1:], lv[2:] + [lv[0]]))
        dw[0] = t_top
        true, est_v, est_s, vbar = piecewise(lv, cu, dw)
        r_v, r_s = ratios(true, est_v, est_s)
        print(f"     {cycles} cycles between {top:.0f} and 112.9 V: averaged voltage {r_v:.3f}, "
              f"supply side {r_s:.3f}, <v_o> = {vbar:+.1f} V")

    print("Threshold numbers")
    for t_c in (40.0, 60.0, 80.0):
        p_safe = (150.0 - t_c) / 2.5
        print(f"   case {t_c:.0f} C: steady limit {p_safe:.1f} W; ceiling of the threshold {FLOOR * p_safe:.1f} W "
              f"(any waveform), {0.68 * p_safe:.1f} W (two-level drive)")
    r_s_term = R_S * 0.37699 ** 2 / 4
    for name, p in (("NPN", 14.4), ("PNP", 12.8), ("MOSFET, larger", 18.5)):
        print(f"   full power into 300 pF, {name}: simulated {p} W, reading about {p + r_s_term:.1f} W")


if __name__ == "__main__":
    main()
