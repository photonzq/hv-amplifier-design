"""Closed-form numbers of Section 5.13 (a sustained short at the output, the response time an
extra shutdown needs, and full-scale steps into large capacitors) and of the gate-zener sizing in
Section 6.2. No circuit simulation; the device curves are read by eye off the data sheets in
refs/datasheets/ (figure and page numbers next to each set of points).

Design A's output stage: +-120 V rails, R_S = 47 ohm between outi and the load connector, the
feedback taken from outi, current limit 0.9-1.2 A (Section 5.4), emitter resistors R_O = 1 ohm
(0.82 ohm source resistors with MOSFETs). A short "at the connector" is a short after R_S.

Usage: python short_circuit_numbers.py
"""
import numpy as np

from make_figures import soa_line

V_RAIL = 120.0      # V, each rail
R_S = 47.0          # ohm, series output resistor
R_O = 1.0           # ohm, emitter resistors (bipolar)
R_O_FET = 0.82      # ohm, source resistors (MOSFET)
I_LIM = (0.9, 1.2)  # A, the limit range of the simulations (Section 5.4)
V_ONSET = 0.7       # V, limiter onset across R_O (Eq. 17)
V_P = 100.0         # V, full-scale output amplitude
F0, C_L = 2e6, 300e-12
V_CLIP = 113.0      # V, design A's clipping level on +-120 V rails
T_JMAX = 150.0      # C


def loglog(x, pts):
    xs, ys = zip(*pts)
    return float(np.exp(np.interp(np.log(x), np.log(xs), np.log(ys))))


def inv_loglog(y, pts):
    xs, ys = zip(*pts)
    return float(np.exp(np.interp(np.log(y), np.log(ys), np.log(xs))))


# MJE15034 (onsemi, Rev. 7), Fig. 2 p. 2, case at 25 C. DC line: the one Figure 18 uses.
_v, _i = soa_line()
MJE_DC = list(zip(_v[1:], _i[1:]))
MJE_100MS = [(28.0, 8.3), (50.7, 2.86), (100.0, 0.46), (164.0, 0.123), (200.0, 0.069), (350.0, 0.0133)]
# MJE15034, Fig. 3 p. 2: single-pulse r(t), times in s; Z = 2.5 K/W * r
MJE_Z = [(t, 2.5 * r) for t, r in [(1e-5, 0.010), (1e-4, 0.032), (1e-3, 0.092), (1e-2, 0.29),
                                   (1e-1, 0.71), (1.0, 0.97), (10.0, 1.0)]]
# FQP3P50 (onsemi), Fig. 11 p. 4, single pulse, K/W (R_thJC 1.47 K/W)
FQP_Z = [(1e-5, 0.013), (1e-4, 0.045), (1e-3, 0.19), (1e-2, 0.55), (1e-1, 1.0), (1.0, 1.4), (10.0, 1.47)]
# FDD5N50NZ (Rev. C1), Fig. 11 p. 4, single pulse, K/W (R_thJC 2.0 K/W)
FDD_Z = [(1e-5, 0.03), (1e-4, 0.21), (1e-3, 0.85), (1e-2, 1.87), (1e-1, 2.0), (10.0, 2.0)]
# Full-power dissipation into 300 pF at 2 MHz (Table A; Table 55 for the MOSFETs) and R_thJC
DEVICES = [("MJE15034", 2.5, 14.4, MJE_Z), ("FDD5N50NZ", 2.0, 18.3, FDD_Z), ("FQP3P50", 1.47, 17.0, FQP_Z)]

# Second-breakdown lines of sister parts (case at 25 C), read off their plots: (V, {pulse: I in A})
SISTERS = [
    ("MJE15032 (onsemi, Fig. 2 p. 3)", 72.0, {"250 ms": 0.34, "50 ms": 0.53, "10 ms": 0.93, "100 us": 16.0}),
    ("MJE5731 (onsemi, Fig. 5 p. 3)", 150.0, {"DC": 0.058, "1 ms": 0.29, "500 us": 0.55, "100 us": 3.0}),
    ("TIP50 (Fairchild, Fig. 3 p. 3)", 160.0, {"DC": 0.116, "1 ms": 0.56, "500 us": 1.33, "100 us": 2.0}),
    ("2SC4793 (Toshiba, p. 3)", 160.0, {"DC": 0.046, "100 ms": 0.065, "10 ms": 0.085, "1 ms": 0.10}),
]
SB_DERATE_PER_K = 0.5 / 125.0   # MJE5731, Fig. 4 p. 3: second-breakdown factor 1 at 25 C, 0.5 at 150 C


def connector_short(v_cmd, i_lim, r_o=R_O):
    """Short after R_S, DC command v_cmd: current, V_CE, P(device), P(R_S)."""
    i = min(v_cmd / R_S, i_lim)
    vce = V_RAIL - i * (R_S + r_o)
    return i, vce, i * vce, i * i * R_S


def connector_short_sine(v_amp, i_lim, n=20001):
    """Short after R_S, sine command (quasi-static, ideal loop): mean P of one device and of R_S."""
    th = np.linspace(0.0, 2 * np.pi, n)
    i = np.clip(v_amp * np.sin(th) / R_S, -i_lim, i_lim)
    p_npn = np.where(i > 0, i * (V_RAIL - i * (R_S + R_O)), 0.0)
    return float(np.mean(p_npn)), float(np.mean(i * i * R_S))


def main():
    rt = R_S + R_O
    print("Eq. 54: I* = V_rail/(2(R_S+R_O)) = %.3f A, P* = V_rail^2/(4(R_S+R_O)) = %.1f W at %.0f V"
          % (V_RAIL / (2 * rt), V_RAIL ** 2 / (4 * rt), V_RAIL / 2))
    rtf = R_S + R_O_FET
    print("  with 0.82 ohm: P* = %.1f W at %.3f A" % (V_RAIL ** 2 / (4 * rtf), V_RAIL / (2 * rtf)))
    print("  limiter onset 0.7 A is reached at a command of %.1f V" % (V_ONSET / R_O * R_S))

    print("\nTable: short at the connector, DC command (bipolar)")
    print("%8s %6s %7s %7s %7s %7s %8s %8s %6s %6s" % ("command", "I_lim", "I", "V_CE", "P_Q", "P_RS",
                                                       "I_DC", "I_100ms", "/DC", "/100ms"))
    rows = [(v, I_LIM[1]) for v in (10, 20, 30, 40)] + [(100, I_LIM[0]), (100, I_LIM[1])]
    for v, il in rows:
        i, vce, pq, prs = connector_short(v, il)
        idc, i100 = loglog(vce, MJE_DC), loglog(vce, MJE_100MS)
        print("%8.0f %6.2f %7.3f %7.1f %7.1f %7.1f %8.3f %8.3f %6.2f %6.2f"
              % (v, il, i, vce, pq, prs, idc, i100, i / idc, i / i100))
    for v in np.arange(5.0, 12.0, 0.5):     # where the locus crosses the DC line
        i, vce, pq, _ = connector_short(v, 1.2)
        if i > loglog(vce, MJE_DC):
            print("  the short leaves the DC line at a command of %.1f V: %.3f A at %.1f V, %.1f W"
                  % (v, i, vce, pq))
            break
    print("  hot case 60 C, second-breakdown factor %.2f (MJE5731 Fig. 4): fault / derated 100 ms line"
          % (1 - SB_DERATE_PER_K * 35))
    for v, il in rows:
        i, vce, _, _ = connector_short(v, il)
        print("    command %3.0f V, I_lim %.2f A: %.2f" % (v, il, i / ((1 - SB_DERATE_PER_K * 35) * loglog(vce, MJE_100MS))))

    print("\nFull-scale sine into the short (mean per device, R_S)")
    for il in I_LIM:
        pq, prs = connector_short_sine(V_P, il)
        print("  I_lim %.2f A: device %.1f W, R_S %.1f W" % (il, pq, prs))

    print("\nSeries resistance for survival without shutdown")
    for rs in (47, 100, 150, 200):
        r = rs + R_O
        g = np.hypot(1.0, 2 * np.pi * F0 * rs * C_L)
        print("  R_S %3d ohm: P* %5.1f W at %.3f A; MJE15034 DC line at 60 V %.2f A; outi for 100 V at 2 MHz"
              " into 300 pF %5.1f V; pole %.2f MHz" % (rs, V_RAIL ** 2 / (4 * r), V_RAIL / (2 * r),
                                                       loglog(60.0, MJE_DC), 100 * g,
                                                       1 / (2 * np.pi * rs * C_L) / 1e6))
    print("  Commercial amplifier: 300 mA carries +-130 V into 300 pF up to %.2f MHz" % (0.3 / (2 * np.pi * C_L * 130) / 1e6))

    print("\nEq. 55: junction temperature after a 75 W short from full power")
    for t_case in (60.0, 40.0):
        for name, rjc, p0, zc in DEVICES:
            tj0 = t_case + p0 * rjc
            dp = 75.0 - p0
            z_need = (T_JMAX - tj0) / dp
            t = inv_loglog(z_need, zc) if z_need < zc[-1][1] else float("inf")
            print("  case %.0f C, %-9s: T_J0 %5.1f C, dP %4.1f W, Z to 150 C %.3f K/W after %8.2f ms;"
                  " rise after 0.3 ms %4.1f K, after 1 ms %4.1f K"
                  % (t_case, name, tj0, dp, z_need, t * 1e3, dp * loglog(3e-4, zc), dp * loglog(1e-3, zc)))

    print("\nSecond breakdown of sister parts, current against the longest line given")
    for name, v, lines in SISTERS:
        base = list(lines.values())[0]
        print("  %-32s at %3.0f V: " % (name, v) + ", ".join("%s %.3g A (x%.1f)" % (k, x, x / base)
                                                          for k, x in lines.items()))
    print("  MJE15034 at 72 V: DC %.3f A, 100 ms %.3f A (x%.1f); at 162 V: DC %.3f A, 100 ms %.3f A (x%.1f)"
          % (loglog(72, MJE_DC), loglog(72, MJE_100MS), loglog(72, MJE_100MS) / loglog(72, MJE_DC),
             loglog(162, MJE_DC), loglog(162, MJE_100MS), loglog(162, MJE_100MS) / loglog(162, MJE_DC)))

    print("\nEq. 56: trip time of a first-order average, t = tau ln(P/(P - P_th))")
    for tau in (0.2e-3, 0.3e-3):
        for pth in (20.0, 25.0):
            print("  tau %.1f ms, P_th %.0f W: " % (tau * 1e3, pth) + ", ".join(
                "%.0f W -> %.2f ms" % (p, tau * np.log(p / (p - pth)) * 1e3) for p in (75.0, 50.0, 33.0, 25.0, 23.0)
                if p > pth))

    print("\nEq. 57: full-scale step into a large capacitor at the limit (bipolar, 1.2 A)")
    il = I_LIM[1]
    dv = 2 * V_P - il * R_S
    vce0, vce1 = V_RAIL + V_P - il * (R_S + R_O), V_RAIL - V_P - il * R_O
    p_avg = il * 0.5 * (vce0 + vce1)
    print("  load moves %.1f V while limited; V_CE %.1f V -> %.1f V; P %.0f W -> %.0f W, mean %.0f W"
          % (dv, vce0, vce1, il * vce0, il * vce1, p_avg))
    print("  MJE15034 at %.0f V: DC %.3f A, 100 ms %.3f A" % (vce0, loglog(vce0, MJE_DC), loglog(vce0, MJE_100MS)))
    for c in (100e-9, 1e-6, 10e-6):
        t = c * dv / il
        print("  C = %5.0f nF: %8.1f us, junction rise about %.0f K" % (c * 1e9, t * 1e6, p_avg * loglog(t, MJE_Z)))
    i_edge = C_L * 2200e6
    print("  specified 300 pF edge: %.2f A at V_CE %.0f V" % (i_edge, V_RAIL + V_P - i_edge * (R_S + R_O)))

    print("\nGate zeners: |V_GS| at the fault current (Fig. 2 p. 3 of each data sheet, typical curves)")
    print("  FDD5N50NZ, V_DS 20 V:  1 A 4.8 / 5.4 / 5.7 V; 3 A 5.35 / 5.8 / 6.0 V (150 / 25 / -55 C)")
    print("  FQP3P50, V_DS -50 V:   1 A 4.9 / 5.2 / 5.5 V; 3 A about 6.0 V at all three")
    print("  largest current of a short behind R_S without the limiter: %.2f A" % (V_RAIL / R_S))
    c12 = 45.0 * (15.0 / 12.0) ** (np.log(125.0 / 45.0) / np.log(15.0 / 5.6))
    print("  MMBZ12VALT1G bidirectional capacitance at 1 V by interpolation in V_BR (Fig. 3 p. 4): %.0f pF" % c12)
    for cz in (30.0, 60.0):
        print("  C_z %2.0f pF: draw %.1f-%.1f mA; share of C_gs %.0f %% (FQP3P50 500 pF) and %.0f %% (FDD5N50NZ"
              " 326 pF); resonance lower by at most %.0f %%"
              % (cz, cz * 5.7e-3, cz * 23e-3, 100 * cz / 500, 100 * cz / 326, 100 * (1 - 1 / np.sqrt(1 + cz / 326))))


if __name__ == "__main__":
    main()
