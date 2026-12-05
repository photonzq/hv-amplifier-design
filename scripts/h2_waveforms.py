"""The output transistors' currents over one period of the full-power 2 MHz sine into 300 pF, for
the cases of h2_trace.py, read from their saved runs (no simulation): where in the cycle each
transistor conducts, how much current the off-going one still carries at the handover near each
voltage peak, and the even part of the output error, e(t) = [v(t) + v(t + T/2)]/2, which holds
every even harmonic and nothing else.

Usage: python h2_waveforms.py [case ...]      (default: real sym_out swap_rb)
       python h2_waveforms.py tau          (the base time constants of the two output cards)
"""
import sys

import numpy as np

import hvamp_sim as H

F0 = 2e6
RO = 1.0
DEV = {"real": "mje15034", "sym_out": "mje15034_sym", "swap_rb": "hyb_rb", "swap_cjc": "hyb_cjc"}


def load(name, cl="300"):
    d = H.cols(H.RUNS / "sine" / f"vfa_h2_{name}_{DEV[name]}" / f"cl{cl}p_2MHz" / "sine.txt")
    t_end = H.sine_tran(F0)[0]
    n = 2000
    tu = np.linspace(t_end - 1 / F0, t_end, n, endpoint=False)
    col = [np.interp(tu, d[:, 0], d[:, k]) for k in range(1, 5)]
    vo, voi, vo1, vo2 = col
    return tu, vo, voi, (vo1 - voi) / RO, (voi - vo2) / RO


def base_time_constants(ic=0.1):
    """tau_B = r_bb (C_je + g_m tau_F) of each output card at ic, with g_m = ic/(NF V_T) and C_je
    from the card's junction law at the idle base-emitter voltage (SPICE's linear extension
    above FC VJE)."""
    import h2_trace as T
    vt = 0.025852
    for name, fname, vbe in (("MJE15034", "MJE15034_onsemi.lib", 0.56), ("MJE15035", "MJE15035_onsemi.lib", 0.62)):
        p = {k: float(v) for k, v in T.card(fname).items()}
        gm = ic / (p["NF"] * vt)
        cje, vje, mje, fc = p["CJE"], p["VJE"], p["MJE"], p.get("FC", 0.5)
        if vbe < fc * vje:
            cj = cje / (1 - vbe / vje) ** mje
        else:
            cj = cje / (1 - fc) ** (1 + mje) * (1 - fc * (1 + mje) + mje * vbe / vje)
        cd = gm * p["TF"]
        tau = p["RB"] * (cj + cd)
        print(f"{name}: at {ic*1e3:.0f} mA g_m = {gm:.2f} S, g_m tau_F = {cd*1e9:.2f} nF, C_je({vbe:.2f} V) = "
              f"{cj*1e9:.2f} nF, r_bb = RB = {p['RB']:.2f} ohm -> tau_B = {tau*1e9:.1f} ns, {tau*F0*360:.1f} deg at 2 MHz")


def main():
    if "tau" in sys.argv[1:]:
        base_time_constants()
        return
    names = sys.argv[1:] or ["real", "sym_out", "swap_rb"]
    for name in names:
        t, vo, voi, i15, i16 = load(name)
        n = len(t)
        th = (t - t[0]) * F0 * 360.0
        # the fundamental's phase, so that angles are quoted against the output voltage
        x1 = np.sum(vo * np.exp(-2j * np.pi * np.arange(n) / n)) * 2 / n
        phi = -np.degrees(np.angle(x1)) - 90.0         # v = |x1| sin(theta - phi)
        ang = (th - phi) % 360.0
        k_pos, k_neg = int(np.argmax(vo)), int(np.argmin(vo))
        even = 0.5 * (vo + np.roll(vo, -n // 2))
        print(f"##### {name}: 300 pF, 2 MHz")
        for label, k in (("positive peak", k_pos), ("negative peak", k_neg)):
            w = (np.arange(n) - k) % n
            win = (w < n // 8) | (w > n - n // 8)
            print(f"   near the {label} ({vo[k]:.1f} V): smallest NPN current {i15[win].min()*1e3:6.1f} mA, "
                  f"smallest PNP current {i16[win].min()*1e3:6.1f} mA, largest through-current "
                  f"{np.minimum(i15, i16)[win].max()*1e3:6.1f} mA")
        print(f"   peak currents: NPN {i15.max():.3f} A, PNP {i16.max():.3f} A; even part of the output: "
              f"{np.ptp(even)*1e3:.0f} mV peak to peak, largest at {ang[int(np.argmax(np.abs(even)))]:.0f} deg "
              f"of the output's sine")
        for a in range(0, 360, 30):
            k = int(np.argmin(np.abs(((ang - a + 180) % 360) - 180)))
            print(f"      {a:3d} deg: v_out {vo[k]:7.1f} V, i_NPN {i15[k]*1e3:7.1f} mA, i_PNP {i16[k]*1e3:7.1f} mA, "
                  f"even part {even[k]*1e3:6.1f} mV")


if __name__ == "__main__":
    main()
