"""Numbers behind the part-value rationale of Section 3: the operating points of designs A and B
(every bias current computed from node voltages and resistor values), and, for design A, the
voltage-amplifier current and the high-impedance node's slope during a +-100 V step into 300 pF,
which give the node capacitance.  The charging current is Q9's collector current passed on by its
cascode Q11; the currents at the collector terminals of Q11 and Q12 are not the charging current,
because each includes the displacement current of the transistor's own collector-base capacitance.
Each quantity is printed next to the closed-form estimate the note uses, with the difference.

Runs two operating points and one 1.2 us transient (a few seconds in all).  With the argument
"saved" it only re-analyses the saved step (no simulation), with the note's G_m and I_C1.

Usage: python value_rationale_numbers.py [saved]
"""
import math
import re

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
B = dict(ri=135, rx=3.3, rb1="2.827k", ilim=1, rf=1500, rg=38.46)
VT = 0.025852                       # thermal voltage at 27 C


def op_values(ng, design, over, tag):
    body = H.bench(design, "mje15034", "VIN in 0 DC 0\n", 47, 300e-12, over)
    folder = H.RUNS / "rationale" / f"op_{tag}"
    devs = "@q.x1.xq13.q1[ic] @q.x1.xq14.q1[ic]" + (" @q.x1.qc[ic]" if H.amp_text(design, "mje15034", over)[1].get("clamp_ra") else "")
    H.run(ng, H.write(folder, H.deck(f"op {tag}", "mje15034", body, f"op\nprint all\nprint {devs}"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    v = {}
    for m in re.finditer(r"std(?:out|err) (\S+) = ([-+0-9.eE]+)", log):
        name = m.group(1)
        if "#" in name:
            continue
        v[name[2:-1] if name.startswith("v(") else name] = float(m.group(2))
    return v


def show(name, sim, est=None, unit=""):
    if est is None:
        print(f"   {name:58s} {sim:10.4g} {unit}")
    else:
        print(f"   {name:58s} {sim:10.4g} {unit}   estimate {est:.4g} {unit}   "
              f"({(est - sim) / sim * 100:+.0f} %)")


def main():
    models.prepare()
    ng = NgSpice()
    # ------------------------------------------------------------------ design A
    v = op_values(ng, "vfa", A, "A")
    x = lambda n: v[f"x1.{n}"]
    print("design A operating point (+-120 V rails)")
    it = (x("etn") + 12) / 66.5
    show("tail current, NPN pair I_t (mA)", it * 1e3, (2.0 - 0.67) / 66.5 * 1e3)
    show("tail current, PNP pair (mA)", (12 - x("etp")) / 66.5 * 1e3)
    show("V_BE of the tail transistor QTN (V)", x("btn") - x("etn"))
    ic1 = (120 - x("a1")) / 100
    show("collector current of Q1 through RC1 (mA)", ic1 * 1e3, it / 2 * 1e3)
    show("drop across RC1 (V)", 120 - x("a1"))
    i9 = (120 - x("e9")) / 33
    veb9 = x("e9") - x("a1")
    show("V_EB of the VAS transistor Q9 (V)", veb9, 0.66)
    show("VAS idle current, Eq. (7) (mA)", i9 * 1e3, ((it / 2) * 100 - 0.66) / 33 * 1e3)
    show("VAS idle current from the measured drops (mA)", i9 * 1e3, (ic1 * 100 - veb9) / 33 * 1e3)
    show("V_CE of input transistor Q1 (V)", x("c1") - x("e1"))
    show("V_CE of VAS transistor Q9 (V)", x("e9") - x("k1"))
    vbb = x("bp") - x("bn")
    show("bias-spreader voltage bp - bn (V)", vbb)
    ird = (x("d1") - x("d2")) / 68
    show("V_EB of the output transistor Q16 at idle (V)", x("o2") - x("d2"))
    show("current in RD, Eq. (11) with both junctions and 2 I_q R_O (mA)", ird * 1e3,
         (x("d1") - x("o1") + x("o2") - x("d2") + (x("o1") - x("o2"))) / 68 * 1e3)
    # the clamp across the link: its collector current and its divider's current
    vlink = x("d1") - x("d2")
    i_div = (x("bcl") - x("d2")) / 1000.0
    i_clamp = (x("d1") - x("bcl")) / 820.0 - i_div      # current into RCA minus that into RCB = QC's base current
    show("voltage across the link d1 - d2 (V)", vlink)
    show("clamp divider current V_BE(QC)/RCB (mA)", i_div * 1e3)
    show("V_BE of the clamp transistor QC (V)", x("bcl") - x("d2"))
    show("clamp transistor's collector current (mA)", v.get("@q.x1.qc[ic]", float("nan")) * 1e3)
    show("drivers' collector currents Q13 / Q14 (mA)", v.get("@q.x1.xq13.q1[ic]", float("nan")) * 1e3)
    show("   ... Q14 (mA)", abs(v.get("@q.x1.xq14.q1[ic]", float("nan"))) * 1e3)
    iq = (x("o1") - v["outi"]) / 1.0
    show("output-pair idle current (mA)", iq * 1e3)
    rb1 = float(str(A["rb1"]).replace("k", "e3"))
    irb = (x("bp") - x("bb")) / rb1
    show("current in RB1 (mA)", irb * 1e3)
    show("V_BE of QB (V)", x("bb") - x("bn"))
    show("(1 + RB1/RB2) V_BE(QB), the spreader voltage estimate (V)", vbb,
         (1 + rb1 / 1000) * (x("bb") - x("bn")))
    show("V_BE of the output transistor Q15 at idle (V)", x("d1") - x("o1"))
    show("V_BE of the limiter QL1 at idle (V)", x("bl1") - v["outi"])
    p_rf = 0.0
    del p_rf
    # small-signal quantities used in the loop estimate
    re_in = VT / ic1
    gm1 = 1 / (2 * (re_in + 100))
    re9 = VT / i9
    gm_tot = 2 * gm1 * 100 / (33 + re9)
    print("   small-signal estimate: r_e(Q1) = %.2f ohm, g_m1 = %.3f mS, r_e(Q9) = %.2f ohm, "
          "G_m = %.2f mS" % (re_in, gm1 * 1e3, re9, gm_tot * 1e3))
    # ------------------------------------------------------- design A, step into 300 pF
    body = H.bench("vfa", "mje15034", "VIN in 0 DC 0 PULSE(-2.5 2.5 200n 1n 1n 1.8u 4u)\n", 47, 300e-12, A)
    ns = H.op_nodeset(ng, "vfa", "mje15034", A, 47, -2.5)
    folder = H.RUNS / "rationale" / "step_A_300p"
    ctl = "save " + " ".join(STEP_VECS) + "\ntran 0.1n 1.2u 0 0.1n\nwrdata step.txt " + " ".join(STEP_VECS)
    H.run(ng, H.write(folder, H.deck("step A", "mje15034", body + ns, ctl), "step.cir"))
    analyze_step(folder, gm_tot, ic1)
    # ------------------------------------------------------------------ design B
    design_b(ng)


STEP_VECS = ["v(x1.bp)", "v(x1.bn)", "v(out)", "@q.x1.xq11.q1[ic]", "@q.x1.xq12.q1[ic]", "@q.x1.ql1[ic]",
             "@q.x1.q9[ic]"]
# KSA1381 card: BF = 148 and IKF = 0.2163 A; its high-injection factor q_b = (1 + sqrt(1 + 4 I_C/IKF))/2
# lowers the current gain at the 32 mA of a full-speed edge
BF11, IKF11 = 148.0, 0.2163
C_MU11, C_MU12 = 2.02e-12, 1.73e-12        # at the operating point (pole_plan.py)


def analyze_step(folder, gm_tot, ic1):
    """Node capacitance from the steepest point of the saved step: the charging current is Q9's
    collector current passed on by its cascode Q11 (less Q11's base current).  The currents at the
    collector terminals of Q11 and Q12 are not used, because each includes the displacement current
    of that transistor's own collector-base capacitance, which is part of the node."""
    d = H.cols(folder / "step.txt")
    t = d[:, 0]
    col = {n: d[:, 1 + k] for k, n in enumerate(STEP_VECS)}
    m = (t > 0.2e-6) & (t < 0.6e-6)
    slope = np.gradient(col["v(x1.bp)"][m], t[m])
    k = int(np.argmax(slope))
    i9 = -col["@q.x1.q9[ic]"][m]                # PNP: collector current flows out of the terminal
    i11 = -col["@q.x1.xq11.q1[ic]"][m]
    i12 = col["@q.x1.xq12.q1[ic]"][m]
    beta11 = BF11 / ((1 + math.sqrt(1 + 4 * i9[k] / IKF11)) / 2)
    alpha11 = beta11 / (beta11 + 1)
    print("design A, +-100 V step into 300 pF (rising edge)")
    show("steepest slope of node bp (V/us)", slope[k] / 1e6)
    show("node bp at that instant (V)", col["v(x1.bp)"][m][k])
    show("collector current of Q9 at that instant (mA)", i9[k] * 1e3)
    show("largest Q9 current during the edge, Eq. (19) (mA)", i9.max() * 1e3, (2 * ic1 * 100 - 0.75) / 33 * 1e3)
    show("Q11's current gain at that current (card BF, IKF)", beta11)
    net = alpha11 * i9[k]
    show("charging current, Q9's current times Q11's alpha (mA)", net * 1e3)
    cnode = net / slope[k]
    show("node capacitance = charging current / slope (pF)", cnode * 1e12, 13.43)
    fast = slope > 0.5 * slope[k]
    show("median of that ratio over the fast part of the edge (pF)", float(np.median(alpha11 * i9[fast] / slope[fast])) * 1e12)
    print("   (fast part: bp from %.1f V to %.1f V)" % (col["v(x1.bp)"][m][fast][0], col["v(x1.bp)"][m][fast][-1]))
    show("Q11 terminal current (mA)", i11[k] * 1e3)
    show("   alpha I_9 - terminal current, divided by the slope (pF)", (net - i11[k]) / slope[k] * 1e12, C_MU11 * 1e12)
    show("Q12 terminal current (mA); Q12 is cut off", i12[k] * 1e3)
    show("   terminal current divided by the slope (pF)", i12[k] / slope[k] * 1e12, C_MU12 * 1e12)
    show("limiter QL1 current at that instant (mA)", col["@q.x1.ql1[ic]"][m][k] * 1e3)
    show("slew rate from Eq. (23) with this capacitance (V/us)", slope[k] / 1e6, net / (cnode * 1e6))
    fc = 1 / 40 * gm_tot / (2 * math.pi * cnode)
    print("   loop crossover estimate beta G_m / (2 pi C_node), Eq. (22) = %.2f MHz (simulated 7.24 MHz without load, "
          "Table E)" % (fc / 1e6))


def design_b(ng):
    # ------------------------------------------------------------------ design B
    v = op_values(ng, "cfa", B, "B")
    x = lambda n: v[f"x1.{n}"]
    print("design B operating point (+-120 V rails)")
    show("current of QI1 through RI1 (mA)", (12 - x("ei1")) / 135 * 1e3, (2.0 - 0.65) / 135 * 1e3)
    show("current of QI2 through RI2 (mA)", (x("ei2") + 12) / 135 * 1e3)
    show("current of Q3 through R3 (mA)", (x("x3") - v["inn"]) / 3.3 * 1e3)
    show("current of Q4 through R4 (mA)", (v["inn"] - x("x4")) / 3.3 * 1e3)
    show("mirror input current through RM7 (mA)", (120 - x("em7")) / 100 * 1e3)
    show("mirror output current through RM8 (mA)", (120 - x("em8")) / 100 * 1e3)
    show("mirror input current through RM9 (mA)", (x("em9") + 120) / 100 * 1e3)
    show("output-pair idle current (mA)", (x("o1") - v["outi"]) * 1e3)
    show("bias-spreader voltage bp - bn (V)", x("bp") - x("bn"))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["saved"]:
        analyze_step(H.RUNS / "rationale" / "step_A_300p", 26.45e-3, 9.37e-3)
    else:
        main()
