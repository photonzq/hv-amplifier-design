"""Write standalone, commented netlists of the final designs to netlists/, generated from the
same functions as the simulations (so they cannot drift from what was simulated), then run
each one once through ngspice as a check.  The netlists use only standard dot analyses, so
they also open in LTspice; the model files are included from ../sim/models/_lib/.

Usage: python export_netlists.py [file.cir ...]    (default: all netlists; names given on the
       command line restrict the writing and the check to those files)"""
import sys
from pathlib import Path

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "netlists"

# bias resistors RB1 for 50 mA of output idle current with the clamp across the drivers' link
# (clamp_bias.py); the clamp itself comes with the designs' defaults (hvamp_sim.CLAMP)
A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
B = dict(ri=135, rx=3.3, rb1="2.827k", ilim=1, rf=1500, rg=38.46)
# in-production variants
A_FZTIN = dict(A, hvn="FZT458", hvp="FZT558", drvn="KSC3503", drvp="KSA1381", vcn="KSC3503", vcp="KSA1381",
               rb1="2740")
A_ALLFZT = dict(A, hvn="FZT458", hvp="FZT558", n_drv=2, rd=100, rb1="2752")

PARTS_FZTIN = """\
* In this variant XQ5-XQ8 (input cascodes, fixed voltage) are Diodes FZT458/FZT558 (400 V,
* SOT-223, in production).  XQ11/XQ12 (VAS cascodes, whose collectors swing with the output)
* and XQ13/XQ14 (drivers, up to 4.3 W) are KTC3503/KTA1381 (KEC, TO-126), modelled with the
* Fairchild KSC3503/KSA1381 cards because their data sheets give the same figures.
"""
PARTS_ALLFZT = """\
* In this variant every 300 V position is a Diodes FZT458/FZT558 (400 V, SOT-223, in
* production).  Each driver is two FZT parts in parallel (XQ13/XQ13B, XQ14/XQ14B) with 4.7-ohm
* emitter ballast resistors (R13A/B, R14A/B), so that each carries about 2.1 W at full drive;
* RD is 100 ohm here; with the clamp the drivers' standing current is 18.5 mA, about
* 1.1 W per driver at idle and 2.1 W at full drive.
"""

PARTS_A = """\
* Parts of design A, the symmetric voltage-feedback amplifier (subcircuit HVA):
*   Q1/Q2, Q3/Q4  complementary input pairs on +-12 V (2N3904/2N3906 class), each with
*                 100-ohm emitter resistors; the degeneration lowers the transconductance so
*                 that the dominant-pole capacitors can be small, which raises the slew rate
*   QTN/QTP       19-mA tail current sources ((2.0 V - VBE)/66.5 ohm, note Eq. 18)
*   XQ5-XQ8       300-V cascodes (KSC3503/KSA1381, bases at +-6 V) that keep the input pairs
*                 at about 5 V and take the high voltage
*   RC1-RC4       100-ohm loads to the +-120 V rails; the drop across RC1 (RC3) drives the
*                 PNP (NPN) VAS transistor, so the VAS idles at (I_tail/2*RC - VEB)/REV = 7 mA
*                 and can swing to about 34-37 mA when the input pair switches fully (note Eq. 19)
*   Q9/Q10        voltage-amplification (VAS) transistors with 33-ohm emitter resistors
*   XQ11/XQ12     300-V cascodes of the VAS, bases 6 V inside the rails (VCV1, VCV2)
*   QB, RB1, RB2  VBE multiplier between bp and bn; RB1 sets the output idle current (50 mA)
*   CB            10 nF across the multiplier, so the two halves move together at speed
*   CC1/CC2       3 pF from each VAS node to ground: the dominant pole (with the device
*                 capacitances, about 14 pF in all), for 53-61 degrees of phase margin
*   XQ13/XQ14     drivers (KSC3503/KSA1381) with RD = 68 ohm between their emitters
*   CDD           1 uF across RD: supplies the current that recharges the output pair's
*                 collector-base capacitance on each edge, which RD alone cannot (note
*                 Section 3.1); its value sets the ripple across the link, 3 mV at full power
*   QC, RCA, RCB  clamp across RD: a VBE multiplier (2N3904, 820 ohm over 1 kOhm, 5 mA at idle)
*                 that carries the part of that charge, 30 mA on average at 2 MHz and full
*                 swing, which RD cannot carry, so the output pair's bias settles instead of
*                 drifting at full power (note Section 3.1)
*   XQ15/XQ16     MJE15034/MJE15035 output pair (350 V, 4 A, f_T >= 30 MHz), 1-ohm emitters
*   QL1/QL2       current limiters: they divert the VAS current when the drop across an
*                 emitter resistor reaches one VBE (onset 0.7-0.8 A, limit 0.9-1.2 A)
* Outside the subcircuit: RF/RG set the gain (1 + 3900/100 = 40); RS = 47 ohm isolates the
* load capacitance from the loop; RTERM is the 50-ohm input termination.
"""

PARTS_B = """\
* Parts of design B, the discrete current-feedback amplifier (subcircuit HVA):
*   Q1/Q2, QI1/QI2  diamond input buffer on +-12 V, 9.5 mA per side ((2.0 V - VEB)/135 ohm)
*   Q3/Q4         second half of the diamond; their emitters (through 3.3 ohm) form the
*                 low-impedance inverting input, which takes the feedback current
*   XQ5/XQ6       300-V cascodes (bases at +-6 V)
*   XQ7-XQ10      300-V current mirrors (KSA1381 top, KSC3503 bottom, 100-ohm emitters) that
*                 copy the error current onto the high-impedance nodes bp/bn
*   QB ... QL2    bias spreader, drivers, speed-up capacitor and clamp, output pair and
*                 limiters as in design A
* Outside the subcircuit: RF = 1.5 kOhm and RG = 38.46 ohm (gain 40); in a current-feedback
* amplifier RF, not the gain, sets the bandwidth (about 13 MHz here).
"""

PARTS_C1 = """\
* Parts of design C1, the op-amp front end with supply-current mirrors (subcircuit HVA):
*   XU1           THS3001 current-feedback op amp at a noise gain of about 5.5
*                 (1 + RFB/(RF || RG)); its non-inverting input is the amplifier's input, its
*                 inverting input the RF/RG junction (inn)
*   RFB           1.02 kOhm local feedback from the op amp's output (uo) to inn
*   RL            276-ohm load from uo to ground: the current the op amp delivers into RL and
*                 RFB is drawn from its supply pins
*   XQS1/XQS2     300-V common-base level shifters (KSC3503/KSA1381), bases on the +-15 V
*                 rails; their emitters are the op amp's supply pins (about +-14.3 V) and their
*                 collectors pass its supply currents to the mirrors
*   XQM1/XQM2     300-V current mirror from +120 V (KSA1381, 47-ohm emitter resistors RM1/RM2)
*   XQM3/XQM4     300-V current mirror from -120 V (KSC3503, 47-ohm emitter resistors RM3/RM4)
*   XQ11/XQ12     300-V cascodes from the mirror outputs onto bp/bn, bases 8 V inside the rails
*                 (VCV1, VCV2), which keeps the mirror outputs out of saturation at 55 mA
*   QB, RB1, RB2  VBE multiplier between bp and bn; RB1 = 2782 ohm sets the output idle current
*                 (50 mA)
*   CB, CC1/CC2, XQ13/XQ14, RD, CDD, QC/RCA/RCB, XQ15/XQ16, RO1/RO2
*                 bias-spreader and dominant-pole capacitors, drivers, speed-up capacitor, clamp,
*                 output pair and current limiters QL1/QL2 as in design A
* The node bp/bn therefore receives I(V+) - I(V-), the op amp's output current; the mirrors idle
* at the op amp's quiescent current (about 6 mA).
* Outside the subcircuit: RF = 7.8 kOhm and RG = 236 ohm (gain 1 + RF/RG + RF/(RL + RFB) = 40.07,
* note Eq. 44); RS = 47 ohm isolates the load capacitance from the loop; RTERM is the 50-ohm
* input termination.  The low-voltage rails (VVPL, VVNL) are +-15 V in this design.
* Model of XU1: TI's THS3001 macromodel (SLOJ001) as downloaded, in ti_opamps.lib (see models.py).
"""

PARTS_C2 = """\
* Parts of design C2, the op-amp front end that drives design A's input cascodes (subcircuit HVA):
*   XU1           THS3001 current-feedback op amp on the +-15 V rails, at an error gain of 5
*                 (RFB/RIN) and a noise gain of 6; its non-inverting input takes the RF/RG
*                 junction (inn), because the converter after it inverts
*   RIN, RFB      200-ohm input resistor from the amplifier's input to the inverting input (ni)
*                 and 1-kOhm feedback resistor from the op amp's output (uo) to ni
*   RP, RN        1.13-kOhm converter resistors from uo to the emitters of XQ5 and XQ7; with the
*                 emitters at about +-10.6 V each carries 9.4 mA at idle, design A's current per
*                 side, and a rising op-amp output takes current from XQ5 and gives it to XQ7
*   XQ5/XQ7       300-V input cascodes (KSC3503/KSA1381), bases at +-11.3 V (VCN, VCP)
*   RC1, RC3      100-ohm collector resistors to the +-120 V rails, as in design A
*   Q9/Q10        voltage-amplification (VAS) transistors (2N3906/2N3904) with 33-ohm emitter
*                 resistors REV1/REV2, as in design A
*   XQ11/XQ12     300-V cascodes of the VAS, bases 6 V inside the rails (VCV1, VCV2)
*   QB, RB1, RB2  VBE multiplier between bp and bn; RB1 = 2746 ohm sets the output idle current
*                 (50 mA)
*   CB, CC1/CC2, XQ13/XQ14, RD, CDD, QC/RCA/RCB, XQ15/XQ16, RO1/RO2
*                 bias-spreader and dominant-pole capacitors, drivers, speed-up capacitor, clamp,
*                 output pair and current limiters QL1/QL2 as in design A
* Outside the subcircuit: RF = 3.9 kOhm and RG = 82.98 ohm divide the output by 48, which with the
* error gain of 5 gives a gain of 40 (note Eq. 45); RS = 47 ohm isolates the load capacitance
* from the loop; RTERM is the 50-ohm input termination.  The low-voltage rails (VVPL, VVNL) are
* +-15 V in this design.
* Model of XU1: TI's THS3001 macromodel (SLOJ001) as downloaded, in ti_opamps.lib (see models.py).
"""


PARTS_MOS = """\
* In this variant the output pair is two MOSFET source followers (note Section 6.2):
*   XQ15          FDP5N50NZ: onsemi's model of the N-channel die that is sold as the DPAK
*                 FDD5N50NZ (500 V, 4 A); the TO-220 FDP5N50NZ itself is no longer made
*   XQ16          FQP3P50, P-channel, 500 V, 2.7 A, TO-220
*   RG15/RG16     22-ohm gate stoppers between the drivers' emitters and the gates
*   RD            430 ohm instead of 68 ohm: the two gate-source voltages (about 8.4 V) lie across
*                 it, and 430 ohm keeps the drivers' class-A current near 19 mA
*   RO1/RO2       0.82 ohm instead of 1 ohm: on a fast edge the conducting MOSFET's source resistor
*                 carries the load current plus the current into the other MOSFET's drain-source
*                 capacitance, and the current limiter's threshold (VBE/RO) must clear both (note
*                 Eq. 74); 0.82 ohm raises it by 1/0.82
*   RB1           the VBE multiplier now spans two VBE and two VGS (about 9.8 V); its value for
*                 50 mA of idle current is given in the netlist (a trimmer in a build)
*   (no clamp)    the bipolar stage's clamp is left out: the 8.4 V across the link would turn
*                 it fully on, and RD's 19.6 mA already carries the gate charge that crosses the
*                 link at full power, so the bias settles about 70 mV higher (note Section 6.2)
* Model file: onsemi_mos.lib, the onsemi models as downloaded (see models.py for how ngspice
* reads their PSpice BSIM3 cards).
"""
A_MOS = dict(A, rd=430, rgate=22, ro=0.82, rb1="12663")

PARTS_FOLD = """\
* In this variant each output transistor has a delayed fold-back limit (note Section 5.13):
*   RF1/RF2       1.5-ohm sense resistors in series with RO1/RO2 (nodes m1/m2), so that the fold
*                 transistors sense 2.5 V/A; QL1/QL2 still sense RO alone (emitters at m1/m2)
*   QF1/QF2       fold transistors (2N3904/2N3906); like QL1/QL2 they divert the VAS current from
*                 bp/bn when their base-emitter voltage reaches about 0.65 V
*   RFA1/RFA2     330 ohm from the output transistor's emitter: the current term
*   RFC1/RFC2     130 kOhm from the rail on the same side: the collector-emitter-voltage term
*   RFB1/RFB2     4.3 kOhm from the fold transistor's base to outi
*   CF1/CF2       33 nF from the base to outi: both terms averaged over CF/G = 10.1 us, so the
*                 short high-voltage current pulses of the specified load pass, while a short or a
*                 full-scale step into a large capacitor is folded; the fold line is about
*                 0.28 A - 1.0 mA/V x V_CE of averaged current
*   RZ1/RZ2       10 ohm in series with CF1/CF2 (node zf1/zf2): a zero at 482 kHz in the loop that
*                 the fold transistor closes while it limits; without it that loop rings in shorts
*                 and in steps into large capacitors (note Section 5.13, foldback_loop.py)
*   QD1/QD2       collector diodes of QF1/QF2 (nodes cq1/cq2), simulated as diode-connected 2N3904
*                 because the model library holds no small-signal diode: QF1 only takes current from
*                 bp and QF2 only gives it to bn, so their base-collector junctions cannot conduct the
*                 wrong way on hard edges (a 4 % overshoot of the falling edge into 300 pF without them)
*   CLD1/CLD2     220 pF across RL1/RL2: with RL they cancel the pole of the limiter transistor's
*                 input capacitance while it conducts, which steadies the limiter's own loop (it rings
*                 at 17-26 MHz in sustained limiting without them)
*   RB1           3016 ohm for 50 mA of idle current, since each side's emitter resistance is
*                 now 2.5 ohm
"""
A_FOLD = dict(A, fold=dict(rf=1.5, ra=330, rb=4300, rc=130e3, cf="33n", rz="10", dq=1), rb1="3016", clead="220p")
C2_MOS = dict(rd=430, rgate=22, ro=0.82, rb1="12678")


def netlist(name, design, over, parts, servo=False, src="PULSE(-2.5 2.5 200n 1n 1n 1.8u 4u)", libs=(),
            dev="mje15034"):
    amp, p = H.amp_text(design, dev, dict(over, servo=1) if servo else over)
    body = H.bench(design, dev, f"VIN in 0 DC 0 {src}\n", 47, 300e-12, dict(over, servo=1) if servo else over)
    head = (f"* {name}\n"
            "* +-100 V, DC-10 MHz amplifier for capacitive loads (gain 40, 50-ohm input), +-120 V rails.\n"
            "* Load: 300 pF behind RS = 47 ohm.  Analyses: a +-100 V step (below), or uncomment the\n"
            "* AC sweep.  Run with:  ngspice -b <file>   or open the file in LTspice.\n"
            "* Models: ../sim/models/_lib/ (vendor cards; KSA1381 CJC corrected, see models.py).\n"
            + parts +
            '.include "../sim/models/_lib/lv_models.lib"\n'
            '.include "../sim/models/_lib/onsemi_bjt.lib"\n'
            '.include "../sim/models/_lib/diodes_bjt.lib"\n'
            '.include "../sim/models/_lib/behavioral.lib"\n'
            + "".join(f'.include "../sim/models/_lib/{lib}"\n' for lib in libs) +
            ".options reltol=1e-4 gmin=1e-12 itl1=500 itl4=200\n")
    tail = ("* the amplifier's high-voltage output is node out (across CL); outi is before RS\n"
            ".tran 0.2n 4.2u 0 0.2n\n"
            "* .ac dec 50 1k 200meg\n"
            ".end\n")
    return head + body + tail


PARTS_X4 = """\
* Four complete copies of design A1 (subcircuits HVA1-HVA4, each with its own RF/RG and its
* own 47-ohm RS1-RS4) drive a 1 nF load (CL) in parallel: combined source resistance 11.75 ohm,
* 1.26 A peak at +-100 V and 2 MHz, about 0.31 A per module.  All modules share the one
* 50-ohm input termination (RTERM).  Each module is identical to designA_vfa_fzt_kt.cir.
"""


def netlist_par(name, overs, parts, cl=1e-9, src="PULSE(-2.5 2.5 200n 1n 1n 1.8u 4u)"):
    import parallel_sim as PS
    body, _ = PS.bench_par(overs, f"VIN in 0 DC 0 {src}\n", cl)
    head = (f"* {name}\n"
            "* +-100 V, DC-10 MHz amplifier for capacitive loads (gain 40, 50-ohm input), +-120 V rails.\n"
            "* Analyses: a +-100 V step into 1 nF (below), or uncomment the AC sweep.\n"
            "* Run with:  ngspice -b <file>   or open the file in LTspice.\n"
            + parts +
            '.include "../sim/models/_lib/lv_models.lib"\n'
            '.include "../sim/models/_lib/onsemi_bjt.lib"\n'
            '.include "../sim/models/_lib/diodes_bjt.lib"\n'
            '.include "../sim/models/_lib/behavioral.lib"\n'
            ".options reltol=1e-4 gmin=1e-12 itl1=500 itl4=200\n")
    tail = ("* the load node is out (across CL); outi1-outi4 are the modules' output-stage nodes\n"
            ".tran 0.2n 4.2u 0 0.2n\n"
            "* .ac dec 50 1k 200meg\n"
            ".end\n")
    return head + body + tail


def netlist_bridge(name, n, rs, rb1, cl=1e-9):
    """Bridge drive of a floating load: n design-A1 modules per side on +-65 V rails; side B is
    driven through an ideal inverter (EINV), which a build replaces by a fast inverting buffer
    or by side-B modules wired as inverting amplifiers.  Input +-1.25 V gives +-100 V across the load."""
    import bridge_sim as BS
    saved = dict(H.RAILS)
    H.RAILS.clear()
    H.RAILS.update(BS.RAILS_BRIDGE)
    try:
        body, _ = BS.bench(dict(BS.A1, rb1=str(rb1)), n, rs, "VIN in 0 DC 0 PULSE(-1.25 1.25 200n 1n 1n 1.8u 4u)\n", cl)
    finally:
        H.RAILS.clear()
        H.RAILS.update(saved)
    head = (f"* {name}\n"
            "* Floating load CL between outa and outb, driven in antiphase by two sides of design-A1\n"
            f"* modules ({n} per side, each with its own RF/RG and a {rs:g}-ohm RS), on +-65 V rails.\n"
            "* Each module keeps its gain of 40: +-1.25 V in gives +-50 V per side, +-100 V across CL.\n"
            "* EINV is an ideal inverter for side B. A build needs a fast inverting buffer, or side-B\n"
            "* modules wired as inverting amplifiers of gain -40 (input resistor RF/40, about 98 ohm).\n"
            "* Run with:  ngspice -b <file>   or open the file in LTspice.\n"
            '.include "../sim/models/_lib/lv_models.lib"\n'
            '.include "../sim/models/_lib/onsemi_bjt.lib"\n'
            '.include "../sim/models/_lib/diodes_bjt.lib"\n'
            '.include "../sim/models/_lib/behavioral.lib"\n'
            ".options reltol=1e-4 gmin=1e-12 itl1=500 itl4=200\n")
    tail = ("* the differential load voltage is v(outa)-v(outb)\n"
            ".tran 0.2n 4.2u 0 0.2n\n"
            "* .ac dec 50 1k 200meg\n"
            ".end\n")
    return head + body + tail


def main():
    OUT.mkdir(exist_ok=True)
    models.prepare()
    files = {
        "designA1_bridge2x2_1nF.cir": netlist_bridge("Bridge drive, two design-A1 modules per side, 1 nF floating load",
                                                     2, 22.0, 2792),
        "designA1_bridge4x4_1nF.cir": netlist_bridge("Bridge drive, four design-A1 modules per side, 1 nF floating load",
                                                     4, 47.0, 2792),
        "designA1x4_1nF.cir": netlist_par("Four design-A1 modules in parallel for 1 nF at full swing",
                                          [A_FZTIN] * 4, PARTS_X4),
        "designA_vfa.cir": netlist("Design A: symmetric voltage-feedback amplifier", "vfa", A, PARTS_A),
        "designB_cfa.cir": netlist("Design B: discrete current-feedback amplifier", "cfa", B, PARTS_B),
        "designA_vfa_servo.cir": netlist(
            "Design A with an LT1028-class DC servo (U1: integrator 10k/1n, injection 100 kOhm)",
            "vfa", A, PARTS_A + "*   XU1 (OPBEH, first-order LT1028-like model), RD1/RD2, RSI/CSI, RINJ: DC servo\n",
            servo=True),
        "designA_vfa_fzt_kt.cir": netlist(
            "Design A with in-production small-signal parts: FZT458/FZT558 input cascodes",
            "vfa", A_FZTIN, PARTS_A + PARTS_FZTIN),
        "designA_vfa_allfzt.cir": netlist(
            "Design A with FZT458/FZT558 in every 300 V position, two drivers in parallel per side",
            "vfa", A_ALLFZT, PARTS_A + PARTS_ALLFZT),
        "designC1_opamp_mirrors.cir": netlist(
            "Design C1: THS3001 op-amp front end whose supply currents are mirrored onto the node",
            "opc1", {}, PARTS_C1, libs=("ti_opamps.lib",)),
        "designC2_opamp_cascodes.cir": netlist(
            "Design C2: THS3001 op-amp front end that drives design A's input cascodes",
            "opc2", {}, PARTS_C2, libs=("ti_opamps.lib",)),
        "designA_vfa_foldback.cir": netlist(
            "Design A with a delayed fold-back limit on each output transistor",
            "vfa", A_FOLD, PARTS_A + PARTS_FOLD),
        "designA_vfa_mosfet.cir": netlist(
            "Design A with a MOSFET output pair: FQP3P50 and FDP5N50NZ (the FDD5N50NZ's die)",
            "vfa", A_MOS, PARTS_A + PARTS_MOS, libs=("onsemi_mos.lib",), dev="fqp3p50_fdp5n50nz"),
        "designC2_opamp_cascodes_mosfet.cir": netlist(
            "Design C2 with a MOSFET output pair: FQP3P50 and FDP5N50NZ (the FDD5N50NZ's die)",
            "opc2", C2_MOS, PARTS_C2 + PARTS_MOS, libs=("ti_opamps.lib", "onsemi_mos.lib"), dev="fqp3p50_fdp5n50nz"),
    }
    only = sys.argv[1:]
    if only:
        unknown = sorted(set(only) - set(files))
        if unknown:
            raise SystemExit(f"unknown netlist names: {unknown}; known: {sorted(files)}")
        files = {k: v for k, v in files.items() if k in only}
    for fname, text in files.items():
        with open(OUT / fname, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    # check: run each exported file once (a copy with a .control block that writes the output)
    ng = NgSpice()
    for fname, text in files.items():
        chk = text.replace('.include "../sim/models/_lib/', f'.include "{str(models.LIB.resolve()).replace(chr(92), "/")}/')
        # bridge netlists have a floating load between outa and outb
        vec = "v(outa)-v(outb)" if "CL outa outb" in text else "v(out)"
        chk = chk.replace(".end\n", f".control\nset wr_singlescale\nset wr_vecnames\nrun\nlet vload = {vec}\n"
                                    "wrdata chk.txt vload\n.endc\n.end\n")
        folder = H.RUNS / "export_check" / fname.replace(".cir", "")
        errs = H.run(ng, H.write(folder, chk, "chk.cir"))
        d = np.loadtxt(folder / "chk.txt", skiprows=1, ndmin=2)
        t, v = d[:, 0], d[:, 1]
        print(f"{fname}: errors {errs}; v(out) at 0.15 us {np.interp(0.15e-6, t, v):.2f} V, "
              f"at 1.9 us {np.interp(1.9e-6, t, v):.2f} V, at 3.9 us {np.interp(3.9e-6, t, v):.2f} V")


if __name__ == "__main__":
    main()
