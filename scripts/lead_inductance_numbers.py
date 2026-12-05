"""Closed-form numbers of Section 5.14, the effect of lead and trace inductance.  No new circuit
simulation is run: the script evaluates closed-form expressions with the operating point of
Section 3.5 and reads waveforms that earlier runs saved.  Every number of Section 5.14 is printed
here next to the inputs it comes from.

Inputs (saved results only):
  sim/results/pole_plan.json    g_m, C_pi and C_mu of every transistor at design A's operating point
                                (scripts/pole_plan.py, Section 3.5)
  sim/results/pole_budget.json  design A's simulated loop gain up to 1 GHz (Eq. (37), scripts/pole_budget.py)
  sim/runs/step_probe/A/probe.txt   design A's rising edge into 300 pF (scripts/step_limiter_probe.py)
  sim/runs/sine/<A_TAG>/cl300p_2MHz/sine.txt   design A at 2 MHz into 300 pF (scripts/hvamp_sim.py)
  sim/models/onsemi/*.lib       the bipolar cards' base resistances and the MOSFET models' lead
                                inductances (read only; the models are not redistributed and must
                                be downloaded as sim/models/README.md describes)

Parts (default: all of them):
  inductance  inductance of leads, traces and parts (Table 25; Eqs. (58) and (59))
  loop        the main loop: inductance at the output (Eq. (60)), in the feedback network, and on the
              base side
  follower    the followers' input impedance (Eqs. (61) and (62)), the drivers' threshold base
              inductance (Eqs. (63) and (64), Table 26), their output resistance (Eq. (65)) and the
              output transistors with an open output
  limiter     the limiter's sense voltage on the 300 pF edge with inductance in its sense loop (Eq. (66))
  h2          the second harmonic injected through a shared or a mutual inductance (Eqs. (67) and (68))
  mosfet      the MOSFET followers' resonance with data-sheet lead inductance

Usage: python lead_inductance_numbers.py [part ...]
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "sim" / "results"
RUNS = ROOT / "sim" / "runs"
MODELS = ROOT / "sim" / "models" / "onsemi"
A_TAG = "vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.742k_ilim1.0_mje15034"

MU0 = 4e-7 * math.pi
VT = 0.02585          # kT/q at 27 C, the simulations' temperature
R_S, R_O = 47.0, 1.0  # series and emitter resistors (Figure 2)
R_F, R_G = 3900.0, 100.0
GAIN = 1 + R_F / R_G  # 40, also the noise gain for an error in series with either input
F_C = 7.24e6          # simulated crossover without load and with 300 pF (Table E)
CC = 3e-12            # each dominant-pole capacitor (Figure 3)
I_DRV = 24.5e-3       # each driver's standing current (Section 3.1)
I_Q = 50e-3           # output pair's idle current


def w(f):
    return 2 * math.pi * f


def par(*z):
    """Impedances in parallel."""
    return 1 / sum(1 / x for x in z)


# ----------------------------------------------------------------------------------------------
# model cards (read only)

def card(name):
    """Parameters of a .MODEL card as a dict of floats (upper-case keys), or {} if the file is
    missing (the vendor models are download-only)."""
    p = MODELS / f"{name}_onsemi.lib"
    if not p.exists():
        return {}
    text = p.read_text(encoding="utf-8", errors="replace")
    out = {}
    for k, v in re.findall(r"\b([A-Za-z]+)\s*=\s*([-+0-9.eE]+)", text):
        try:
            out[k.upper()] = float(v)
        except ValueError:
            pass
    return out


def rb_gummel_poon(ib, rb, rbm, irb):
    """Gummel-Poon base resistance with IRB (SPICE): z = [-1 + sqrt(1 + 144 I_B/(pi^2 IRB))] /
    [(24/pi^2) sqrt(I_B/IRB)], r_b = RBM + 3 (RB - RBM)(tan z - z)/(z tan^2 z).  Without IRB the
    card's r_b is RBM + (RB - RBM)/q_b, and without RBM it is RB at every current."""
    z = (-1 + math.sqrt(1 + 144 * ib / (math.pi ** 2 * irb))) / (24 / math.pi ** 2 * math.sqrt(ib / irb))
    return rbm + 3 * (rb - rbm) * (math.tan(z) - z) / (z * math.tan(z) ** 2)


def base_current(c, ic, vcb):
    """DC base current at collector current ic in forward-active operation from the card's
    Gummel-Poon parameters: I_C = I_S e^x / q_b with q_b = q1 (1 + sqrt(1 + 4 q2))/2,
    q1 = 1/(1 - V_BE/VAR + V_CB/VAF), q2 = I_S e^x / IKF, x = V_BE/(NF V_T);
    I_B = I_S e^x / BF + ISE exp(V_BE/(NE V_T)).  Solved for V_BE by bisection."""
    i_s, bf, nf = c["IS"], c["BF"], c.get("NF", 1.0)
    ikf, ise, ne = c.get("IKF", 1e30), c.get("ISE", 0.0), c.get("NE", 1.5)
    vaf, var = c.get("VAF", 1e30), c.get("VAR", 1e30)

    def ic_of(vbe):
        x = vbe / (nf * VT)
        q1 = 1 / (1 - vbe / var + vcb / vaf)
        q2 = i_s * math.exp(x) / ikf
        return i_s * math.exp(x) / (q1 * (1 + math.sqrt(1 + 4 * q2)) / 2)
    lo, hi = 0.3, 1.2
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ic_of(mid) < ic else (lo, mid)
    vbe = (lo + hi) / 2
    return i_s * math.exp(vbe / (nf * VT)) / bf + ise * math.exp(vbe / (ne * VT)), vbe


# ----------------------------------------------------------------------------------------------
# operating point (Section 3.5)

SS = json.loads((RES / "pole_plan.json").read_text(encoding="utf-8"))["small_signal"]
C_N1 = 2 * CC + SS["Q11"]["cmu"] + SS["Q12"]["cmu"]      # node capacitance on the far side of the
#                                                          drivers' base leads: CC1, CC2, Q11, Q12
C_NODE = C_N1 + SS["Q13"]["cmu"] + SS["Q14"]["cmu"]     # Eq. (31): 13.43 pF
C_MU_OUT = SS["Q15"]["cmu"] + SS["Q16"]["cmu"]          # 62.45 pF
F_T_OUT = (SS["Q15"]["fT"] + SS["Q16"]["fT"]) / 2       # 60.46 MHz
F_T_DRV = (SS["Q13"]["fT"] + SS["Q14"]["fT"]) / 2       # 153.7 MHz
C_REFL = 1 / (w(F_T_OUT) * R_S)                         # 56.0 pF, Eq. (35)'s bound


def driver_rb():
    """Base resistances of the four followers at the operating point, from their cards."""
    out = {}
    for q, name, ic, vcb in (("Q13", "KSC3503DS", I_DRV, 118.0), ("Q14", "KSA1381", I_DRV, 118.0),
                             ("Q15", "MJE15034", I_Q, 119.0), ("Q16", "MJE15035", I_Q, 119.0)):
        c = card(name)
        if not c:
            out[q] = (float("nan"), float("nan"), name)
            continue
        ib, vbe = base_current(c, ic, vcb)
        rb = c.get("RB", 0.0)
        rbm = c.get("RBM", rb)
        if "IRB" in c:
            r = rb_gummel_poon(ib, rb, rbm, c["IRB"])
        else:
            r = rbm + (rb - rbm)  # q_b ~ 1 at these currents; equals RB when RBM is absent
        out[q] = (r, ib, name)
    return out


# ----------------------------------------------------------------------------------------------
# inductance of leads, traces and parts

def l_over_plane(h, a):
    """Per-length inductance of a round conductor of radius a whose axis lies at height h above a
    return plane (image method): L' = (mu0/2pi) arccosh(h/a)."""
    return MU0 / (2 * math.pi) * math.acosh(h / a)


def l_wire(length, a):
    """Partial self-inductance of a straight round wire with no nearby return, at high frequency
    (no internal term): L = (mu0 l / 2pi) [ln(2 l / a) - 1]."""
    return MU0 * length / (2 * math.pi) * (math.log(2 * length / a) - 1)


def part_inductance():
    print("=== Inductance of leads, traces and parts")
    print("TO-220, Vishay IRF830 data sheet (doc. 91063 Rev. D, p. 2): L_D 4.5 nH (tab and middle lead),")
    print("  L_S 7.5 nH (outer lead), both 'between lead, 6 mm from package and center of die contact'")
    for name in ("FQP3P50", "FDP5N50NZ", "FQP5N50C"):
        p = MODELS / f"{name}_onsemi.lib"
        if p.exists():
            t = p.read_text(encoding="utf-8", errors="replace")
            vals = {k: float(v) for k, v in re.findall(r"^\s*(L\w+)\s+\S+\s+\S+\s+([-+0-9.eE]+)", t, re.M)}
            rs = {k: float(v) for k, v in re.findall(r"^\s*(RL\w+)\s+\S+\s+\S+\s+([-+0-9.eE]+)", t, re.M)}
            print(f"  onsemi {name} model: " + ", ".join(f"{k} {v*1e9:.3f} nH" for k, v in vals.items())
                  + "; damping " + ", ".join(f"{k} {v:g} ohm" for k, v in rs.items()))
    h2l = 1.53e-3   # a 1.6 mm two-layer board: top trace to the bottom pour (1.6 mm less two 35 um foils)
    print(f"trace over the bottom pour of a 1.6 mm two-layer board (h = {h2l*1e3:.2f} mm), a flat strip of")
    print("  width w taken as a round conductor of radius w/4:")
    for wd in (0.5e-3, 1e-3, 2e-3):
        print(f"    w = {wd*1e3:.1f} mm: {l_over_plane(h2l, wd/4)*1e6:.3f} nH/mm")
    print(f"  check, w = 1 mm with the microstrip relation L' = Z0 sqrt(eps_eff)/c, Z0 = 85.3 ohm and"
          f" eps_eff = 3.09: {85.3*math.sqrt(3.09)/2.998e8*1e6:.3f} nH/mm")
    print(f"four-layer board for comparison, w = 0.35 mm at h = 0.2 mm: {l_over_plane(0.2e-3, 0.35e-3/4)*1e6:.3f} nH/mm")
    for le in (10e-3, 20e-3):
        print(f"wire with no nearby return, l = {le*1e3:.0f} mm, a = 0.25 mm: {l_wire(le, 0.25e-3)*1e9:.2f} nH "
              f"({l_wire(le, 0.25e-3)/le*1e6:.2f} nH/mm)")
    # a 1 W leaded resistor mounted flat: 9 mm body (current in its surface film, radius 1.5 mm)
    # with its axis 1.5 mm above the board, and two 4 mm leads (radius 0.4 mm) at a mean 0.8 mm
    # above the board; heights over the pour add the board's 1.53 mm
    body = 9e-3 * l_over_plane(1.53e-3 + 1.5e-3, 1.5e-3)
    leads = 8e-3 * l_over_plane(1.53e-3 + 0.8e-3, 0.4e-3)
    print(f"1 W leaded resistor over the pour (9 mm body, 2 x 4 mm leads): body {body*1e9:.2f} nH + leads "
          f"{leads*1e9:.2f} nH = {(body+leads)*1e9:.1f} nH; with no pour, as a 17 mm wire of 0.6 mm mean "
          f"radius: {l_wire(17e-3, 0.6e-3)*1e9:.1f} nH")
    # a 2512 chip: about 5.5 mm of current path, 3.1 mm wide, about 0.35 mm above the board
    chip = 5.5e-3 * l_over_plane(1.53e-3 + 0.35e-3, 3.1e-3 / 4)
    print(f"2512 chip resistor over the pour (5.5 mm path, 3.1 mm wide): {chip*1e9:.2f} nH")
    # a TO-126 lead (no data-sheet value): 6 mm from the body to the board, a 0.75 x 0.5 mm bar taken
    # as a round conductor of radius 0.3 mm, plus a bond wire of about 1.5 mm and 25-50 um diameter
    lead = l_wire(6e-3, 0.3e-3)
    bond = [l_wire(1.5e-3, d / 2) for d in (50e-6, 25e-6)]
    print(f"TO-126 lead, 6 mm to the board: {lead*1e9:.2f} nH; bond wire 1.5 mm: {bond[0]*1e9:.2f}-{bond[1]*1e9:.2f} nH;"
          f" together {(lead+bond[0])*1e9:.1f}-{(lead+bond[1])*1e9:.1f} nH")
    for le in (10e-3, 50e-3):
        print(f"  plus {le*1e3:.0f} mm of 1 mm trace over the pour: {(lead+bond[0]+le*l_over_plane(1.53e-3, 0.25e-3))*1e9:.1f} nH")
    print()


# ----------------------------------------------------------------------------------------------
# the main loop

def part_loop():
    print("=== The main loop")
    for l in (10e-9, 20e-9):
        x = w(F_C) * l
        print(f"L = {l*1e9:.0f} nH between an output die and outi at {F_C/1e6:.2f} MHz: {x:.3f} ohm; lag "
              f"arctan(X/(R_S + R_O)) = {math.degrees(math.atan(x/(R_S+R_O))):.2f} deg")
    x = w(F_C) * 10e-9
    print(f"10 nH in the feedback path: {x:.3f} ohm against R_F = {R_F:.0f} ohm; in R_G's return: "
          f"lag {math.degrees(math.atan(x/R_G)):.2f} deg against R_G = {R_G:.0f} ohm")
    ceq = {"none": C_MU_OUT, "10 nF": 115.9e-12}
    print(f"C_eq (Eq. (35)): {C_MU_OUT*1e12:.2f} pF without load, 115.9 pF with 10 nF")
    for l in (10e-9, 40e-9):
        for k, c in ceq.items():
            f = 1 / (2 * math.pi * math.sqrt(l * c))
            print(f"  L = {l*1e9:.0f} nH with C_eq ({k}) {c*1e12:.1f} pF: resonance {f/1e6:.0f} MHz, "
                  f"sqrt(L/C) = {math.sqrt(l/c):.1f} ohm")
    pb = json.loads((RES / "pole_budget.json").read_text(encoding="utf-8"))["curves"]
    for key in ("A_0pF", "A_10000pF"):
        f = np.array(pb[key]["f"])
        m = np.array(pb[key]["mag_t"])
        vals = [20 * math.log10(float(np.exp(np.interp(math.log(fq), np.log(f), np.log(m))))) for fq in
                (74e6, 100e6, 150e6, 201e6)]
        print(f"  simulated |T| ({key}) at 74 / 100 / 150 / 201 MHz: " + " / ".join(f"{v:.1f}" for v in vals) + " dB")
    print()


# ----------------------------------------------------------------------------------------------
# followers

def z_follower(f, rb, gm, cpi, ze):
    """Impedance looking into a follower's base (hybrid-pi without C_mu, r_pi omitted):
    Z_in = r_b + z_pi + (1 + g_m z_pi) Z_E with z_pi = 1/(j w C_pi), so g_m z_pi = w_T'/(j w)."""
    zpi = 1 / (1j * w(f) * cpi)
    return rb + zpi + (1 + gm * zpi) * ze


def z_outi(f, case, c_outi, c_term=5e-12):
    """Impedance from outi to ground: 'open' = C at outi, R_S into the output terminal's own
    capacitance, and the feedback network; 'loaded' = R_S into 300 pF, with C at outi."""
    zc = 1 / (1j * w(f) * c_outi)
    if case == "open":
        return par(zc, R_S + 1 / (1j * w(f) * c_term), R_F + R_G)
    return par(zc, R_S + 1 / (1j * w(f) * 300e-12))


def half(q_drv, q_out, rbs):
    """Common-mode half circuit (CB ties bp to bn and CDD ties d1 to d2, so each driver sees half
    the node and each output transistor half of outi's admittance)."""
    d, o = SS[q_drv], SS[q_out]
    return dict(gm_d=d["gm"], cpi_d=d["cpi"], cmu_d=d["cmu"], rb_d=rbs[q_drv][0], wt_d=w(d["fT"]),
                gm_o=o["gm"], cpi_o=o["cpi"], cmu_o=o["cmu"], rb_o=rbs[q_out][0], wt_o=w(o["fT"]),
                cn=C_N1 / 2)


def z_output_base(f, h, case, c_outi, l_e_out=0.0):
    """Output transistor seen at its die base: its input branch in parallel with C_mu (to the
    collector, an AC ground through the decoupling)."""
    ze = R_O + 1j * w(f) * l_e_out + 2 * z_outi(f, case, c_outi)
    zin = z_follower(f, h["rb_o"], h["gm_o"], h["cpi_o"], ze)
    return par(zin, 1 / (1j * w(f) * h["cmu_o"]))


def z_driver_in(f, h, case, c_outi, l_e=0.0, full=True):
    """Driver seen at its die base, with inductance l_e between its emitter and the output die's
    base; full=False replaces the output transistor by its C_mu alone (the closed form)."""
    zb = z_output_base(f, h, case, c_outi) if full else 1 / (1j * w(f) * h["cmu_o"])
    zin = z_follower(f, h["rb_d"], h["gm_d"], h["cpi_d"], 1j * w(f) * l_e + zb)
    return par(zin, 1 / (1j * w(f) * h["cmu_d"]))


def loop_threshold(h, case, c_outi, r_x=0.0, l_e=0.0, full=True):
    """Smallest base inductance for which the series loop node capacitance - L_b - R_x - driver
    has a negative real part where its reactance crosses zero upwards (Kurokawa's condition).
    Returns (L_b, f) or (nan, nan) if none below 2 uH."""
    fs = np.logspace(np.log10(5e6), np.log10(5e9), 6000)

    zd = z_driver_in(fs, h, case, c_outi, l_e, full)   # vectorised over the frequency grid

    def crossing(lb):
        z = 1 / (1j * w(fs) * h["cn"]) + 1j * w(fs) * lb + r_x + zd
        s = np.sign(z.imag)
        idx = np.nonzero((s[:-1] < 0) & (s[1:] > 0))[0]
        for i in idx:
            if z.real[i] < 0:
                return fs[i]
        return None
    lo, hi = 0.0, 2e-6
    if crossing(hi) is None:
        return float("nan"), float("nan")
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if crossing(mid) is not None else (mid, hi)
    return hi, crossing(hi)


def closed_form(rtot, wt, ce, cn, l_e=0.0):
    """Eq. (64): L_b,crit = R (1 + C_E/C_n')/w_T + L_E C_E/C_n', at f_0 = 1/(2 pi sqrt((L_b + L_E) C_ser)),
    C_ser = C_n' C_E/(C_n' + C_E)."""
    lb = rtot * (1 + ce / cn) / wt + l_e * ce / cn
    cser = cn * ce / (cn + ce)
    return lb, 1 / (2 * math.pi * math.sqrt((lb + l_e) * cser))


def part_follower():
    print("=== Followers")
    rbs = driver_rb()
    for q, (r, ib, name) in rbs.items():
        print(f"{q} ({name}): base current {ib*1e3:.3f} mA, base resistance at the operating point {r:.3f} ohm")
    c13 = card("KSC3503DS")
    if c13:
        for beta in (100.0, 150.0, c13["BF"]):
            print(f"  KSC3503 with I_B = 24.5 mA / {beta:.0f}: r_b = "
                  f"{rb_gummel_poon(I_DRV/beta, c13['RB'], c13['RBM'], c13['IRB']):.3f} ohm")
    print(f"node: C_node {C_NODE*1e12:.2f} pF (Eq. (31)); beyond the drivers' base leads C_n' = CC1 + CC2 + "
          f"C_mu11 + C_mu12 = {C_N1*1e12:.2f} pF")
    print(f"C_mu15 + C_mu16 = {C_MU_OUT*1e12:.2f} pF; f_T,out {F_T_OUT/1e6:.2f} MHz; reflected bound "
          f"1/(w_T,out R_S) = {C_REFL*1e12:.2f} pF; f_T,drv {F_T_DRV/1e6:.2f} MHz")
    wt_o = w(F_T_OUT)
    print("Output transistors, series input resistance r_b + Re Z_E + (w_T/w) Im Z_E, pair in parallel:")
    for f in (100e6, 150e6, 200e6, 300e6, 400e6):
        loaded = R_O / 2 + R_S
        for c in (0.0, 15e-12):
            ze = loaded if c == 0 else R_O / 2 + par(R_S, 1 / (1j * w(f) * c))
            re_ = ze.real if isinstance(ze, complex) else ze
            im_ = ze.imag if isinstance(ze, complex) else 0.0
            r = re_ + wt_o / w(f) * im_
            print(f"  {f/1e6:4.0f} MHz, load as a short behind R_S, {c*1e12:4.0f} pF at outi: {r:7.1f} ohm")
        for c in (5e-12, 10e-12, 20e-12):
            r = R_O / 2 - wt_o / (w(f) ** 2 * c)
            print(f"  {f/1e6:4.0f} MHz, open output, {c*1e12:4.0f} pF in all at outi: {r:7.1f} ohm")
    print(f"  threshold capacitance at outi with a large load, 1/(w_T R_S): {C_REFL*1e12:.1f} pF "
          f"({1/(w(30e6)*R_S)*1e12:.0f} pF at 30 MHz)")
    print("Driver input resistance from Eq. (34), -w_T,drv/(w^2 C_eq), pair:")
    for f in (100e6, 150e6, 200e6, 300e6, 400e6):
        print(f"  {f/1e6:4.0f} MHz: {-w(F_T_DRV)/(w(f)**2*C_MU_OUT):6.1f} ohm without load, "
              f"{-w(F_T_DRV)/(w(f)**2*(C_MU_OUT+C_REFL)):6.1f} ohm with a large load")
    print("Drivers' output resistance (pair) when fed from the capacitive node, Eq. (65):"
          " R_d = w_T/[C (w_T^2 + w^2)]")
    for f in (100e6, 200e6, 300e6, 400e6):
        wt = w(F_T_DRV)
        r1 = wt / (C_NODE * (wt ** 2 + w(f) ** 2))
        print(f"  {f/1e6:4.0f} MHz: {r1:5.1f} ohm (C = C_node, no base inductance)")
    print("Closed form, Eq. (64), per half circuit (each driver with its own r_b and w_T; C_E/C_n' as for the pair):")
    for load, ce in (("open output", C_MU_OUT), ("large load", C_MU_OUT + C_REFL)):
        ratio = ce / C_N1
        print(f"  {load}: C_E = {ce*1e12:.1f} pF, C_E/C_n' = {ratio:.2f}, slope (1 + C_E/C_n')/w_T = "
              f"{(1+ratio)/w(SS['Q13']['fT'])*1e9:.2f} (Q13) / {(1+ratio)/w(SS['Q14']['fT'])*1e9:.2f} (Q14) nH per ohm")
        for q in ("Q13", "Q14"):
            wt = w(SS[q]["fT"])
            rb = rbs[q][0]
            for r_x in (0.0, 10.0, 47.0):
                for l_e in (0.0, 5e-9, 10e-9):
                    lb, f0 = closed_form(rb + r_x, wt, ce, C_N1, l_e)
                    print(f"    {q} r_b {rb:5.2f} + R_x {r_x:4.0f} ohm, L_E {l_e*1e9:4.1f} nH: L_b,crit "
                          f"{lb*1e9:7.1f} nH at {f0/1e6:5.0f} MHz")
    print("Numerical check of Eq. (64) with the full half circuit (output transistor's input branch included):")
    for q_d, q_o in (("Q13", "Q15"), ("Q14", "Q16")):
        h = half(q_d, q_o, rbs)
        for case, c_outi in (("open", 5e-12), ("loaded", 5e-12)):
            for r_x, l_e in ((0.0, 0.0), (0.0, 5e-9), (10.0, 0.0)):
                lb_full, f_full = loop_threshold(h, case, c_outi, r_x, l_e, True)
                lb_cmu, f_cmu = loop_threshold(h, case, c_outi, r_x, l_e, False)
                ce = h["cmu_o"] + (1 / (h["wt_o"] * 2 * R_S) if case == "loaded" else 0.0)
                lb_cf, f_cf = closed_form(h["rb_d"] + r_x, h["wt_d"], ce, h["cn"], l_e)
                print(f"  {q_d}/{q_o} {case:6s} R_x {r_x:4.0f} L_E {l_e*1e9:3.0f} nH: full {lb_full*1e9:7.1f} nH at "
                      f"{f_full/1e6:5.0f} MHz; C_mu only {lb_cmu*1e9:7.1f} nH at {f_cmu/1e6:5.0f} MHz; "
                      f"closed form {lb_cf*1e9:7.1f} nH at {f_cf/1e6:5.0f} MHz")
    print("Threshold table (full half circuit, C_outi 5 pF; open output adds 5 pF at the terminal behind R_S):")
    for q_d, q_o in (("Q13", "Q15"), ("Q14", "Q16")):
        h = half(q_d, q_o, rbs)
        for case in ("open", "loaded"):
            cells = []
            for r_x, l_e in ((0.0, 0.0), (0.0, 5e-9), (10.0, 0.0), (47.0, 0.0)):
                lb, f0 = loop_threshold(h, case, 5e-12, r_x, l_e, True)
                cells.append(f"{lb*1e9:.1f} nH, {f0/1e6:.0f} MHz")
            ce = h["cmu_o"] + (1 / (h["wt_o"] * 2 * R_S) if case == "loaded" else 0.0)
            lb_cf, f_cf = closed_form(h["rb_d"], h["wt_d"], ce, h["cn"], 0.0)
            print(f"  {q_d}/{q_o} {case:6s} | Eq. (64) {lb_cf*1e9:.1f} nH, {f_cf/1e6:.0f} MHz | " + " | ".join(cells)
                  + f"   (C_E {ce*1e12:.1f} pF, C_n' {h['cn']*1e12:.2f} pF, ratio {ce/h['cn']:.2f}, "
                  f"slope {(1+ce/h['cn'])/h['wt_d']*1e9:.2f} nH/ohm)")
    print("Cost of a base stopper R_x at the crossover: drive at the driver's die base, Z_die/(R_x + Z_die):")
    for q_d, q_o in (("Q13", "Q15"), ("Q14", "Q16")):
        h = half(q_d, q_o, rbs)
        for case in ("open", "loaded"):
            zd = z_driver_in(F_C, h, case, 5e-12, 0.0, True)
            for r_x in (22.0, 47.0, 100.0):
                hh = zd / (r_x + zd)
                print(f"  {q_d} {case:6s} Z_die {zd.real/1e3:7.2f} {zd.imag/1e3:+7.2f}j kohm; R_x {r_x:5.0f} ohm: "
                      f"|H| {abs(hh):.5f}, phase {math.degrees(np.angle(hh)):+.3f} deg")
    print("Output transistor at its die base (per half), open output, C_outi 5 pF + 5 pF at the terminal:")
    for q_d, q_o in (("Q13", "Q15"), ("Q14", "Q16")):
        h = half(q_d, q_o, rbs)
        for f in (100e6, 200e6, 300e6, 400e6):
            zo = z_output_base(f, h, "open", 5e-12)
            zl = z_output_base(f, h, "loaded", 5e-12)
            print(f"  {q_o} {f/1e6:4.0f} MHz: open {zo.real:7.2f} {zo.imag:+8.2f}j ohm; loaded {zl.real:7.2f} "
                  f"{zl.imag:+8.2f}j ohm")
    print()


# ----------------------------------------------------------------------------------------------
# the current limiter on the 300 pF edge

def part_limiter():
    print("=== Limiter on design A's rising edge into 300 pF (saved run, Table 15)")
    p = RUNS / "step_probe" / "A" / "probe.txt"
    d = np.loadtxt(p, skiprows=1)
    t, voi, vo1, iql = d[:, 0], d[:, 2], d[:, 3], d[:, 4]
    vs = vo1 - voi                       # voltage across RO1 = the limiter's sense voltage
    i = vs / R_O
    didt = np.gradient(i, t)
    win = (t > 195e-9) & (t < 450e-9)
    k = int(np.argmax(np.where(win, didt, -np.inf)))
    j = int(np.argmax(np.where(win, vs, -np.inf)))
    m = int(np.argmax(np.where(win, iql, -np.inf)))
    t0 = 200e-9
    print(f"peak current {i[j]:.3f} A at {(t[j]-t0)*1e9:.1f} ns, sense voltage then {vs[j]*1e3:.1f} mV; "
          f"limiter peak {iql[m]*1e3:.2f} mA at {(t[m]-t0)*1e9:.1f} ns")
    print(f"steepest current rise {didt[k]*1e-9*1e3:.1f} mA/ns at {(t[k]-t0)*1e9:.1f} ns, current then {i[k]:.3f} A,"
          f" sense voltage {vs[k]*1e3:.0f} mV, limiter {iql[k]*1e6:.2f} uA")
    print(f"  per nanohenry of sense-loop inductance: {didt[k]*1e-9*1e3:.1f} mV at that instant")
    print(f"  inductance that would lift the sense voltage at that instant to the simulated peak: "
          f"{(vs[j]-vs[k])/didt[k]*1e9:.1f} nH")
    # QL1's conduction current follows exp(V_BE/V_T); it is calibrated at the simulated peak.  The
    # saved collector current also holds the displacement current of QL1's collector-base
    # capacitance (about 30 uA early in the edge, while V_BE is only 0.16 V), which does not follow
    # the exponential law, so the saved current itself is not scaled.
    i_cal, v_cal = iql[m], vs[m]
    print(f"Sense voltage v_s + L_s dI/dt, and QL1's conduction current {i_cal*1e3:.2f} mA x exp((v - {v_cal*1e3:.0f} mV)/V_T):")

    def est(ls):
        vsl = vs + ls * didt
        a = int(np.argmax(np.where(win, vsl, -np.inf)))
        return vsl[a], t[a] - t0, i_cal * math.exp((vsl[a] - v_cal) / VT)
    for ls in (0, 2e-9, 5e-9, 10e-9, 20e-9, 30e-9):
        v, tv, il = est(ls)
        print(f"  L_s {ls*1e9:4.0f} nH: peak sense {v*1e3:6.1f} mV at {tv*1e9:5.1f} ns; limiter about {il*1e3:6.2f} mA")
    for target in (3e-3, 10e-3):
        lo, hi = 0.0, 200e-9
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if est(mid)[2] < target else (lo, mid)
        print(f"  limiter about {target*1e3:.0f} mA at L_s = {hi*1e9:.1f} nH")
    print()


# ----------------------------------------------------------------------------------------------
# second harmonic through shared and mutual inductance

def part_h2():
    print("=== Second harmonic injected through a shared or mutual inductance (design A, 2 MHz, 300 pF)")
    p = RUNS / "sine" / A_TAG / "cl300p_2MHz" / "sine.txt"
    d = np.loadtxt(p, skiprows=1)
    f0 = 2e6
    t = d[:, 0]
    tu = np.linspace(t[-1] - 4 / f0, t[-1], 4096, endpoint=False)
    vo, voi, vo1, vo2, ivp, ivn = (np.interp(tu, t, d[:, c]) for c in (1, 2, 3, 4, 5, 6))
    ie1 = (vo1 - voi) / R_O
    ie2 = (voi - vo2) / R_O

    def amp(x, k):
        return abs(np.fft.rfft(x)[4 * k]) * 2 / len(x)
    a1 = amp(vo, 1)
    print(f"output fundamental {a1:.2f} V, second harmonic {20*math.log10(amp(vo, 2)/a1):.1f} dBc (Table 18: -52.2 dBc)")
    i2 = {}
    for name, x in (("NPN emitter current", ie1), ("PNP emitter current", ie2), ("positive rail", -ivp),
                    ("negative rail", ivn), ("NPN minus PNP (outi's load)", ie1 - ie2)):
        i2[name] = amp(x, 2)
        print(f"  {name:28s}: peak {np.max(np.abs(x)):.3f} A, 4 MHz component {i2[name]*1e3:6.1f} mA")
    ip = float(np.max(ie1))
    print(f"  half-sine model 2 I_p/(3 pi) with I_p = {ip:.3f} A: {2*ip/(3*math.pi)*1e3:.1f} mA")
    h2a = 10 ** (-52.2 / 20) * a1
    for name in ("NPN emitter current", "positive rail"):
        i2r = i2[name]
        v_nh = w(2 * f0) * i2r * 1e-9
        out = GAIN * v_nh
        print(f"per nH carrying the {name}'s 4 MHz component ({i2r*1e3:.1f} mA): {v_nh*1e3:.3f} mV at the input, "
              f"{out*1e3:.1f} mV at the output, {20*math.log10(out/a1):.1f} dBc; equal to design A's -52.2 dBc "
              f"({h2a*1e3:.0f} mV) at {h2a/(GAIN*w(2*f0)*i2r)*1e9:.2f} nH, 20 dB below it at "
              f"{h2a/10/(GAIN*w(2*f0)*i2r)*1e9:.3f} nH")
    # capacitance from outi into the 50-ohm-terminated input
    c = 0.1e-12
    v_outi = amp(voi, 1)
    i_c = w(f0) * c * v_outi
    e = i_c * 25.0
    print(f"0.1 pF from outi ({v_outi:.1f} V at 2 MHz) into 50 ohm || 50 ohm: {i_c*1e6:.0f} uA, {e*1e3:.2f} mV, "
          f"{e/2.5*100:.3f} % of the 2.5 V input")
    # mutual inductance of two parallel traces over a plane (image method)
    h = 1.53e-3
    for s in (5e-3, 10e-3, 20e-3):
        mp = MU0 / (4 * math.pi) * math.log(1 + (2 * h / s) ** 2)
        print(f"  mutual inductance of two traces {s*1e3:.0f} mm apart over the pour: {mp*1e6:.4f} nH/mm "
              f"({mp*20e-3*1e9:.2f} nH over 20 mm)")
    print()


# ----------------------------------------------------------------------------------------------
# MOSFET followers

def part_mosfet():
    print("=== MOSFET followers (Section 6.2)")
    f_sim = 0.83e9
    for name in ("FDP5N50NZ", "FQP3P50"):
        p = MODELS / f"{name}_onsemi.lib"
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8", errors="replace")
        lv = {k: float(v) for k, v in re.findall(r"^\s*(L\w+)\s+\S+\s+\S+\s+([-+0-9.eE]+)", t, re.M)}
        model = lv["Lgate"] + lv["Lsource"]
        real = 7.5e-9 + 7.5e-9
        print(f"{name}: gate + source in the model {model*1e9:.2f} nH; two TO-220 outer leads {real*1e9:.1f} nH "
              f"(ratio {real/model:.1f}); 0.83 GHz scaled by 1/sqrt(ratio): {f_sim/math.sqrt(real/model)/1e6:.0f} MHz; "
              f"with 10 nH more of trace: {f_sim/math.sqrt((real+10e-9)/model)/1e6:.0f} MHz")
    print()


def figure_data():
    """Data for Figure 33: (a) the drivers' threshold base inductance against a series base resistor,
    full half circuit; (b) the sense voltage on the 300 pF edge with L_s."""
    d = np.loadtxt(RUNS / "step_probe" / "A" / "probe.txt", skiprows=1)
    t, voi, vo1 = d[:, 0], d[:, 2], d[:, 3]
    vs = vo1 - voi
    didt = np.gradient(vs / R_O, t)
    edge = dict(t_ns=(t - 200e-9) * 1e9, sense={ls: vs + ls * 1e-9 * didt for ls in (0, 10, 20)},
                peak=float(np.max(vs)))
    rbs = driver_rb()
    r_x = np.array([0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50], dtype=float)
    thr = {}
    for q_d, q_o, label in (("Q13", "Q15", "NPN half"), ("Q14", "Q16", "PNP half")):
        h = half(q_d, q_o, rbs)
        for case in ("open", "loaded"):
            thr[(label, case)] = np.array([loop_threshold(h, case, 5e-12, r, 0.0, True)[0] for r in r_x])
    return edge, r_x, thr


PARTS = {"inductance": part_inductance, "loop": part_loop, "follower": part_follower,
         "limiter": part_limiter, "h2": part_h2, "mosfet": part_mosfet}


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for name in args or list(PARTS):
        PARTS[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
