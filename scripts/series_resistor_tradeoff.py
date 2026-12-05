"""The bandwidth-for-safety trade of a larger series output resistor in Section 5.13: what R_S of
100, 150 or 200 ohm instead of 47 ohm would change in design A. Closed-form and quasi-static numbers
only, no circuit simulation.

For each R_S: the load's response at 2 MHz into 300 pF, the swing outi needs for 100 V across the
load and the rails that implies, the full-power dissipation per output transistor (ideal class B,
ideal loop at outi) with its peak stress against the MJE15034's DC line, a sustained short behind
R_S, a full-scale step into a large capacitor, a +-100 V step into 300 pF with outi ramping at
design A's slew rate, and the output stage's lag with 10 nF from Eqs. (35)-(36). The MJE15034 lines
come from short_circuit_numbers.py.

Usage: python series_resistor_tradeoff.py
"""
import numpy as np

import short_circuit_numbers as S

C_L, F0, V_P = 300e-12, 2e6, 100.0
R_O = 1.0
CLIP_MARGIN = 7.0          # V, design A clips about 7 V inside its rails (113 V on 120 V)
SLEW = 2200e6              # V/s, design A's slew rate at outi into 300 pF
I_LIM = (0.9, 1.2)
# Eqs. (35)-(36) of Section 3.5: collector-base capacitance of the output pair, node capacitance,
# drivers' and output transistors' f_T at the operating point, crossover
C_MU, C_NODE, FT_DRV, FT_OUT, F_C = 62.45e-12, 13.43e-12, 153.7e6, 60.5e6, 7.2e6


def full_power(rs, v_rail, n=20001):
    """Ideal class B, ideal loop at outi: mean and peak dissipation of the NPN, R_S's power."""
    th = np.linspace(-np.pi, np.pi, n)
    ip = 2 * np.pi * F0 * C_L * V_P
    i = ip * np.cos(th)
    v_l = V_P * np.sin(th)
    vce = v_rail - v_l - i * (rs + R_O)
    p = np.where(i > 0, i * vce, 0.0)
    k = int(np.argmax(p))
    return float(np.mean(p)), float(p[k]), float(vce[k]), float(i[k]), ip ** 2 / 2 * rs


def step_300p(rs, dt=0.05e-9, t_end=1.2e-6):
    """+-100 V step: outi ramps at SLEW, the load follows through R_S (first-order)."""
    t = np.arange(0.0, t_end, dt)
    outi = np.minimum(-V_P + SLEW * t, V_P)
    v = np.empty_like(t)
    v[0] = -V_P
    tau = rs * C_L
    for k in range(1, len(t)):
        v[k] = v[k - 1] + (outi[k - 1] - v[k - 1]) * dt / tau
    frac = (v + V_P) / (2 * V_P)
    t10, t90 = t[np.argmax(frac >= 0.1)], t[np.argmax(frac >= 0.9)]
    t1 = t[np.where(np.abs(frac - 1) > 0.01)[0][-1] + 1]
    return (t90 - t10) * 1e9, float(np.max(np.diff(v)) / dt) / 1e6, t1 * 1e9, float(np.max(outi - v) / rs)


def stage_lag(rs, c_load, ft_out=FT_OUT, ft_drv=FT_DRV):
    """Eqs. (35)-(36): reflected capacitance, the output stage's pole and its lag at the crossover."""
    refl = 1 / (2 * np.pi * ft_out * rs)
    fac = 0.0 if c_load == 0 else rs / (rs + 1 / (2 * np.pi * F_C * c_load))
    c_eq = C_MU + refl * fac
    f_os = ft_drv * C_NODE / c_eq
    return refl * 1e12, f_os / 1e6, float(np.degrees(np.arctan(F_C / f_os)))


def main():
    print("R_S | f_RC | load at 2 MHz | outi for 100 V | rails needed | max load amplitude at 2 MHz on"
          " +-120 V | highest f for +-100 V on +-120 V")
    for rs in (47, 100, 150, 200):
        f_rc = 1 / (2 * np.pi * rs * C_L)
        g = np.hypot(1, F0 / f_rc)
        print("%4d ohm | %5.2f MHz | %5.2f dB, %5.1f deg | %5.1f V | +-%5.1f V | %5.1f V | %4.2f MHz"
              % (rs, f_rc / 1e6, -20 * np.log10(g), -np.degrees(np.arctan(F0 / f_rc)), V_P * g,
                 V_P * g + CLIP_MARGIN, (120 - CLIP_MARGIN) / g,
                 f_rc * np.sqrt(((120 - CLIP_MARGIN) / V_P) ** 2 - 1) / 1e6))

    print("\nFull power, 100 V at 2 MHz across 300 pF (class B, ideal loop): NPN mean / peak, R_S")
    for rs in (47, 100, 150, 200):
        g = np.hypot(1, 2 * np.pi * F0 * rs * C_L)
        for v_rail in sorted({120.0, max(120.0, np.ceil(V_P * g + CLIP_MARGIN))}):
            pm, pk, vce, ipk, prs = full_power(rs, v_rail)
            print("  R_S %3d ohm, rails +-%3.0f V: mean %5.1f W, peak %5.1f W at %5.1f V and %.3f A"
                  " (%.1f x the DC line), R_S %5.1f W" % (rs, v_rail, pm, pk, vce, ipk,
                                                         ipk / S.loglog(vce, S.MJE_DC), prs))

    print("\nSustained short behind R_S (rails +-120 V): worst device power, R_S at a 100 V command and at the clip")
    for rs in (47, 100, 150, 200):
        rt = rs + R_O
        i_star = 120 / (2 * rt)
        il = I_LIM[1]
        p_star = 120 ** 2 / (4 * rt) if i_star <= il else il * (120 - il * rt)
        i_used = min(i_star, il)
        vce = 120 - i_used * rt
        idc = S.loglog(vce, S.MJE_DC)
        i100 = min(100 / rs, il)
        iclip = min(113 / rs, il)
        print("  R_S %3d ohm: %5.1f W at %.3f A and %5.1f V; DC line %.2f A (x0.86 hot: %.2f A); junction"
              " at a 60 C case %5.0f C; R_S %4.0f W at 100 V, %4.0f W at the clip"
              % (rs, p_star, i_used, vce, idc, 0.86 * idc, 60 + 2.5 * p_star, i100 ** 2 * rs, iclip ** 2 * rs))

    print("\nFull-scale step into a large capacitor (-100 V -> +100 V): start of the step")
    for rs in (47, 100, 150, 200):
        for il in I_LIM:
            demand = 2 * V_P / rs
            i0 = min(demand, il)
            vce0 = 120 + V_P - i0 * (rs + R_O)
            print("  R_S %3d ohm, limit %.1f A: demand %.2f A -> %.2f A at %5.1f V, %5.0f W (DC line %.2f A)"
                  % (rs, il, demand, i0, vce0, i0 * vce0, S.loglog(max(vce0, 13), S.MJE_DC)))
    for c in (1e-6, 10e-6):
        print("  energy into R_S per full step, 2 C V_p^2: C = %g uF: %.0f mJ; at 1 kHz square wave %.0f W"
              % (c * 1e6, 2 * c * V_P ** 2 * 1e3, 2 * c * V_P ** 2 * 2 * 1e3))

    print("\n+-100 V step into 300 pF, outi ramping at 2200 V/us (model): 10-90 %, steepest load slope, 1 % settling, peak current")
    for rs in (47, 100, 150, 200):
        t1090, slope, t1, ipk = step_300p(rs)
        print("  R_S %3d ohm: %5.0f ns, %5.0f V/us, %5.0f ns, %.2f A" % (rs, t1090, slope, t1, ipk))

    print("\nEqs. (35)-(36): reflected capacitance bound, output stage's pole and lag at %.1f MHz" % (F_C / 1e6))
    for rs in (47, 200):
        for ft_out in (FT_OUT, 30e6):
            for c in (300e-12, 10e-9):
                refl, f_os, lag = stage_lag(rs, c, ft_out=ft_out)
                print("  R_S %3d ohm, f_T,out %4.1f MHz, %5.0f pF: bound %5.1f pF, f_os %5.1f MHz, lag %4.1f deg"
                      % (rs, ft_out / 1e6, c * 1e12, refl, f_os, lag))

    print("\nBest damping resistor of Eq. (38), R ~ 1/(2 pi f_r C_0): 200 ohm matches f_r C_0 = %.2f MHz nF"
          % (1 / (2 * np.pi * 200) * 1e3))


if __name__ == "__main__":
    main()
