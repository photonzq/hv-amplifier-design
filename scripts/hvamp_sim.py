"""ngspice prototypes of a discrete +-100 V, DC-2 MHz amplifier for capacitive loads.

Target (to match or beat a commercial +-130 V, DC-10 MHz laboratory amplifier): gain 40, 50-ohm input, +-100 V or
more of swing on +-120 V rails, 1400 V/us or more, 10 MHz small-signal bandwidth, stable
with any capacitive load, full swing at 2 MHz into 300 pF.

Designs (subcircuit pins: inp inn outi vp vn vpl vnl; the gain network, the series output
resistor RS and the load sit outside, so that the loop can be broken for loop-gain runs):
  vfa   symmetric voltage-feedback amplifier: complementary degenerated input pairs on
        +-12 V with high-voltage cascodes, resistor loads to the +-120 V rails that drive a
        complementary, cascoded voltage-amplification stage (VAS); VBE-multiplier bias;
        double emitter-follower output.
  cfa   discrete current-feedback amplifier: diamond input buffer on +-12 V, high-voltage
        cascodes, high-voltage current mirrors into the same bias spreader and output stage.
  opc1  design C1: a THS3001 current-feedback op amp at a noise gain of about 5.5 whose supply
        currents, carried by common-base level shifters, are mirrored onto design A's node.
  opc2  design C2: the THS3001 at an error gain of 5 drives the emitters of design A's input
        cascodes through resistors; design A's collector resistors, VAS and node follow.
  Output pairs (OUTPUT_DEVICES): MJE15034/MJE15035 by default; the MOSFET pairs of Section 6.2
  (FQP3P50 with FDP5N50NZ or FQP5N50C) with the overrides of mosfet_output_stage.py: gate
  stoppers (rgate), RD = 430 ohm, RB1 for 50 mA; 'cgd_add' adds gate-drain capacitance (diagnosis).
  'cboard' (a dict of node: pF) adds a layout's copper capacitance to ground at the output stage's
  nodes bp, bn, d1, d2, o1, o2 and outi (Section 5.17, board_capacitance_sim.py).
  The servo variant adds a first-order op-amp model (LT1028-like: 75 MHz, 15 V/us) as a DC
  servo that compares the output divided by 40 with the input.  Design C runs its op amp from
  +-15 V low-voltage rails (parameter vlow).

Usage:  python hvamp_sim.py <check> [design ...]
  checks: op, ac, loop, step, sine, noise, all
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

import models
from ngspice_shared import NgSpice

ROOT = Path(__file__).resolve().parent.parent
SIM = ROOT / "sim"
RUNS = SIM / "runs"
RESULTS = SIM / "results"

RAILS = dict(vp=120.0, vn=-120.0, vpl=12.0, vnl=-12.0)

# The clamp across the drivers' link (Section 3.1): a 2N3904 VBE multiplier with RCA = 820 ohm
# and RCB = 1 kOhm, about 5 mA at idle.  It is part of every bipolar output stage; the MOSFET
# stage, with about 8.4 V across its link, has none (output_stage skips it when rgate is set).
CLAMP = dict(clamp_ra="820", clamp_rb="1k")

# Full-power sines settle for SINE_SETTLE before SINE_KEEP periods are stored, every SINE_STEP
# (ngspice's interp option; the internal step stays at 0.25 ns).  The output pair's bias takes
# about 20 us to settle with the clamp (cdd_long_runs.py); ten periods from t = 0 do not.
SINE_SETTLE, SINE_KEEP, SINE_STEP = 45e-6, 10, 2e-9
INTERP = ".options interp\n"


def sine_tran(f0: float, max_step: float | None = None, settle: float | None = None) -> tuple[float, str]:
    """End time and transient line of a full-power sine run.  The largest internal step is
    0.25 ns at 1 MHz and above (every run of the note's tables); below 1 MHz it grows as 1/f0,
    to at most 2 ns, so that the slow sines of distortion_sweeps.py stay short; max_step
    overrides it (the sweep's time-step check).  settle replaces SINE_SETTLE (the sweep's
    longer runs at 3 MHz)."""
    t0 = settle if settle else SINE_SETTLE
    t_end = t0 + SINE_KEEP / f0
    step = max_step if max_step else min(2e-9, 0.25e-9 * max(1.0, 1e6 / f0))
    return t_end, f"tran {SINE_STEP:g} {t_end:.6g} {t0:.6g} {step:.4g}\n"

# ------------------------------------------------------------------ output devices
# The output pair is chosen by name; each entry gives the subcircuit text (pins C B E)
# and the include it needs.  'generic' is a placeholder card for a 350-V, 4-A, ~30-MHz
# power transistor, used only to debug decks until the vendor models are in place.
OUTPUT_DEVICES = {
    "mje15034": dict(text="", n="MJE15034", p="MJE15035"),
    # for diagnosis only (h2_trace.py): the MJE15034 with its own mirror image as the PNP
    "mje15034_sym": dict(text="", n="MJE15034", p="MJE15034M"),
    "mje15032": dict(text="", n="MJE15032", p="MJE15033"),
    # MOSFET output pairs (onsemi models, pins D G S in the order C B E; Section 6.2 of the note):
    # the P-channel FQP3P50 with the N-channel FDP5N50NZ (whose die is sold as the DPAK FDD5N50NZ)
    # or with the FQP5N50C.  They need the overrides of mosfet_output_stage.py (gate stoppers,
    # drivers' emitter resistor, bias spreader).
    "fqp3p50_fdp5n50nz": dict(text="", n="FDP5N50NZ", p="FQP3P50"),
    "fqp3p50_fqp5n50c": dict(text="", n="FQP5N50C", p="FQP3P50"),
    "generic": dict(
        text="""
.subckt PWRN c b e
Q1 c b e PWRN_G
.model PWRN_G NPN(IS=5e-13 BF=80 VAF=100 IKF=3 ISE=1e-12 NE=1.5 BR=5 RB=3 RE=0.03 RC=0.2
+ CJE=600p VJE=0.7 MJE=0.4 CJC=150p VJC=0.6 MJC=0.4 TF=4.5n XTF=5 VTF=10 ITF=3 TR=300n)
.ends
.subckt PWRP c b e
Q1 c b e PWRP_G
.model PWRP_G PNP(IS=5e-13 BF=80 VAF=100 IKF=3 ISE=1e-12 NE=1.5 BR=5 RB=3 RE=0.03 RC=0.2
+ CJE=600p VJE=0.7 MJE=0.4 CJC=200p VJC=0.6 MJC=0.4 TF=5n XTF=5 VTF=10 ITF=3 TR=300n)
.ends
""", n="PWRN", p="PWRP"),
}


def header(title: str, out_dev: str = "generic") -> str:
    lib = models.LIB
    dev = OUTPUT_DEVICES[out_dev]
    inc = "".join(f".include {lib.name}/{f}\n" for f in ("lv_models.lib", "PMBTA42.txt", "PMBTA92.txt",
                                                       "behavioral.lib", "onsemi_bjt.lib", "diodes_bjt.lib",
                                                       "ti_opamps.lib")
                  + (("onsemi_mos.lib",) if out_dev.startswith("fqp") else ()))
    inc += dev.get("include", "")
    return f"* {title}\n" + inc + dev["text"] + ".options reltol=1e-4 gmin=1e-12 itl1=500 itl4=200\n"


# ------------------------------------------------------------------ designs
def output_stage(p: dict, qn: str, qp: str) -> str:
    """Bias spreader between bp and bn, drivers, emitter-follower outputs.  With
    p['fb_tap'] == 'driver' the drivers' emitter resistor is split and its midpoint dm is
    brought out as the feedback point (output transistors outside the loop)."""
    s = f"""* bias spreader (VBE multiplier) and dominant-pole capacitors
QB bp bb bn 2N3904
RB1 bp bb {p['rb1']}
RB2 bb bn 1k
CB bp bn 10n
CC1 bp 0 {p['cc']}
CC2 bn 0 {p['cc']}
* drivers
"""
    if int(p.get('n_drv', 1)) == 1:
        s += f"XQ13 vp bp d1 {p.get('drvn', p['hvn'])}\nXQ14 vn bn d2 {p.get('drvp', p['hvp'])}\n"
    else:
        # two drivers in parallel per half, each with an emitter ballast resistor, so that
        # each SOT-223 part carries half of the dissipation
        for k in ('A', 'B'):
            s += (f"XQ13{k if k == 'B' else ''} vp bp d1{k.lower()} {p.get('drvn', p['hvn'])}\n"
                  f"R13{k} d1{k.lower()} d1 {p.get('rdb', 4.7)}\n"
                  f"XQ14{k if k == 'B' else ''} vn bn d2{k.lower()} {p.get('drvp', p['hvp'])}\n"
                  f"R14{k} d2{k.lower()} d2 {p.get('rdb', 4.7)}\n")
    if p.get("fb_tap") in ("driver", "dual"):
        s += f"RDA d1 dm {p['rd'] / 2:g}\nRDB dm d2 {p['rd'] / 2:g}\n"
    else:
        s += f"RD d1 d2 {p['rd']}\n"
    if p.get("cdd"):
        # speed-up capacitor across the drivers' emitter resistor: lets each driver pull the
        # opposite output transistor's base during fast slewing (prevents cross-conduction)
        s += f"CDD d1 d2 {p['cdd']}\n"
    if p.get("clamp_ra") and not p.get("rgate"):
        # clamp across the drivers' link: a VBE multiplier that conducts little at idle and
        # takes the part of the output pair's collector-base charge transfer that RD cannot
        # carry once the voltage between the drivers' emitters rises (cdd_long_runs.py)
        s += (f"QC d1 bcl d2 {p.get('clamp_q', '2N3904')}\n"
              f"RCA d1 bcl {p['clamp_ra']}\nRCB bcl d2 {p.get('clamp_rb', '1k')}\n")
    if p.get("rgate"):
        # MOSFET outputs: a gate stopper between each driver's emitter and its output's gate
        # damps the resonance of the gate leads' inductance with the input capacitance
        s += f"""* outputs (MOSFET source followers behind gate stoppers)
RG15 d1 g1 {p['rgate']}
RG16 d2 g2 {p['rgate']}
XQ15 vp g1 o1 {qn}
XQ16 vn g2 o2 {qp}
RO1 o1 outi {p['ro']}
RO2 o2 outi {p['ro']}
"""
        for k in range(2, int(p.get("n_out", 1)) + 1):
            s += (f"RG15_{k} d1 g1_{k} {p['rgate']}\nRG16_{k} d2 g2_{k} {p['rgate']}\n"
                  f"XQ15_{k} vp g1_{k} o1_{k} {qn}\nXQ16_{k} vn g2_{k} o2_{k} {qp}\n"
                  f"RO1_{k} o1_{k} outi {p['ro']}\nRO2_{k} o2_{k} outi {p['ro']}\n")
        if p.get("cgd_add"):
            # diagnosis only: extra gate-drain capacitance on both outputs, to measure how the
            # margin depends on the MOSFETs' reverse-transfer capacitance
            s += f"CGD15 g1 vp {p['cgd_add']}\nCGD16 g2 vn {p['cgd_add']}\n"
    elif p.get("fold"):
        # delayed fold-back limit (Section 5.13, foldback_sim.py): a sense resistor RF in series with each emitter
        # resistor; QL1/QL2 keep sensing R_O alone (their emitters move to m1/m2), while QF1/QF2 sense R_O + RF
        # through RFA, take the output transistor's V_CE through RFC from the rail, with RFB to outi and CF
        # low-passing both, and pull the node as QL1/QL2 do
        f = p["fold"]
        s += f"""* outputs, with the fold-back sense resistors
XQ15 vp d1 o1 {qn}
XQ16 vn d2 o2 {qp}
RO1 o1 m1 {p['ro']}
RF1 m1 outi {f['rf']}
RO2 o2 m2 {p['ro']}
RF2 m2 outi {f['rf']}
"""
        # f['qf'] = 0 keeps the sense resistors and leaves the fold transistors out (diagnosis); f['rz'], when
        # given, is a resistor in series with each CF, which puts a zero into the loop that QF closes while it
        # limits (foldback_loop.py); f['dq'] puts a diode in series with each fold transistor's collector, so that
        # QF1 only takes current from bp and QF2 only gives it to bn (a forward-biased base-collector junction
        # otherwise passes current the wrong way on hard edges).  The model library holds no small-signal diode,
        # so each diode is a diode-connected 2N3904 (collector and base as anode, emitter as cathode).
        if f.get("qf", 1):
            cf1, cf2 = ((f"RZ1 bf1 zf1 {f['rz']}\nCF1 zf1 outi {f['cf']}", f"RZ2 bf2 zf2 {f['rz']}\nCF2 zf2 outi {f['cf']}")
                        if f.get("rz") else (f"CF1 bf1 outi {f['cf']}", f"CF2 bf2 outi {f['cf']}"))
            k1, k2 = ("cq1", "cq2") if f.get("dq") else ("bp", "bn")
            s += f"""* delayed fold-back limiters
QF1 {k1} bf1 outi {p.get('qln', '2N3904')}
RFA1 o1 bf1 {f['ra']}
RFB1 bf1 outi {f['rb']}
RFC1 bf1 vp {f['rc']}
{cf1}
QF2 {k2} bf2 outi {p.get('qlp', '2N3906')}
RFA2 o2 bf2 {f['ra']}
RFB2 bf2 outi {f['rb']}
RFC2 bf2 vn {f['rc']}
{cf2}
"""
            if f.get("dq"):
                s += "* collector diodes of the fold transistors (diode-connected 2N3904)\nQD1 bp bp cq1 2N3904\nQD2 cq2 cq2 bn 2N3904\n"
    else:
        s += f"""* outputs
XQ15 vp d1 o1 {qn}
XQ16 vn d2 o2 {qp}
RO1 o1 outi {p['ro']}
RO2 o2 outi {p['ro']}
"""
        # further output pairs in parallel, each with its own emitter resistors (ballast)
        for k in range(2, int(p.get("n_out", 1)) + 1):
            s += (f"XQ15_{k} vp d1 o1_{k} {qn}\nXQ16_{k} vn d2 o2_{k} {qp}\n"
                  f"RO1_{k} o1_{k} outi {p['ro']}\nRO2_{k} o2_{k} outi {p['ro']}\n")
    if p.get("ilim"):
        # current limiter: when the drop across an emitter resistor reaches one VBE, the
        # limiter transistor diverts the VAS current away from that half's driver
        e1, e2 = ("m1", "m2") if p.get("fold") and not p.get("rgate") else ("outi", "outi")
        s += f"""* current limiters
QL1 bp bl1 {e1} {p.get('qln', '2N3904')}
RL1 o1 bl1 100
QL2 bn bl2 {e2} {p.get('qlp', '2N3906')}
RL2 o2 bl2 100
"""
        if p.get("cml"):
            # a Miller capacitor from each limiter transistor's collector to its base: while the limiter conducts it
            # splits the poles of the loop that the limiter closes (foldback_loop.py 'limiter'); while it is off it
            # is a small capacitance that the output follower bootstraps
            s += f"CML1 bp bl1 {p['cml']}\nCML2 bn bl2 {p['cml']}\n"
        if p.get("clead"):
            # a capacitor across each limiter's base resistor RL: with RL it cancels the pole that the limiter
            # transistor's input capacitance (diffusion, r_pi C_pi = beta tau_F) makes while it conducts
            s += f"CLD1 o1 bl1 {p['clead']}\nCLD2 o2 bl2 {p['clead']}\n"
    if p.get("cboard"):
        # the board's copper capacitance to ground (Section 5.17, board_capacitance_sim.py): one
        # capacitor from each named node of this stage (bp, bn, d1, d2, o1, o2, outi) to ground, in pF
        s += "* board capacitance to ground\n" + "".join(
            f"CBD_{n} {n} 0 {float(v):g}p\n" for n, v in p["cboard"].items())
    return s


VFA_DEFAULT = dict(hvn="KSC3503", hvp="KSA1381", re=100, rt=133, rc=200, rev=33, rb1="2.65k", cc="6p", rd=68, cdd="1u", ro=1.0,
                   **CLAMP)
CFA_DEFAULT = dict(hvn="KSC3503", hvp="KSA1381", ri=270, rx=10, rm=100, rb1="2.95k", cc="0p", rd=68, cdd="1u", ro=1.0,
                   **CLAMP)


def vfa(p: dict, qn: str, qp: str) -> str:
    pins = "inp inn outi vp vn vpl vnl" + (" dm" if p.get("fb_tap") in ("driver", "dual") else "")
    # 'ree': a resistor (a trimmer on a prototype) from emitter to emitter of each input pair, which
    # raises the pairs' transconductance without carrying DC (Section 5.17)
    ree_n = f"REE1 e1 e2 {p['ree']}\n" if p.get("ree") else ""
    ree_p = f"REE2 e3 e4 {p['ree']}\n" if p.get("ree") else ""
    return f"""
.subckt HVA {pins}
* NPN input pair, degenerated, tail current source to vnl, high-voltage cascodes
Q1 c1 inp e1 2N3904
Q2 c2 inn e2 2N3904
RE1 e1 tn {p['re']}
RE2 e2 tn {p['re']}
{ree_n}QTN tn btn etn 2N3904
RTN etn vnl {p['rt']}
VTN btn vnl DC 2.0
VCN bcn 0 DC 6
XQ5 a1 bcn c1 {p['hvn']}
XQ6 a2 bcn c2 {p['hvn']}
RC1 vp a1 {p['rc']}
RC2 vp a2 {p['rc']}
* PNP input pair, mirror image (lvp: the low-voltage PNP type, 2N3906 unless a symmetry check
* of h2_trace.py replaces it)
Q3 c3 inp e3 {p.get('lvp', '2N3906')}
Q4 c4 inn e4 {p.get('lvp', '2N3906')}
RE3 e3 tp {p['re']}
RE4 e4 tp {p['re']}
{ree_p}QTP tp btp etp {p.get('lvp', '2N3906')}
RTP vpl etp {p['rt']}
VTP vpl btp DC 2.0
VCP bcp 0 DC -6
XQ7 b1 bcp c3 {p['hvp']}
XQ8 b2 bcp c4 {p['hvp']}
RC3 b1 vn {p['rc']}
RC4 b2 vn {p['rc']}
* complementary VAS, each with a high-voltage cascode (bases 6 V inside the rails)
Q9 k1 a1 e9 {p.get('lvp', '2N3906')}
REV1 vp e9 {p['rev']}
VCV1 vp bcv1 DC 6
XQ11 bp bcv1 k1 {p.get('vcp', p['hvp'])}
Q10 k2 b1 e10 2N3904
REV2 e10 vn {p['rev']}
VCV2 bcv2 vn DC 6
XQ12 bn bcv2 k2 {p.get('vcn', p['hvn'])}
{output_stage(p, qn, qp)}.ends
"""


def cfa(p: dict, qn: str, qp: str) -> str:
    pins = "inp inn outi vp vn vpl vnl" + (" dm" if p.get("fb_tap") in ("driver", "dual") else "")
    return f"""
.subckt HVA {pins}
* diamond input buffer on +-12 V
Q1 vnl inp e1 2N3906
QI1 e1 bi1 ei1 2N3906
RI1 vpl ei1 {p['ri']}
VI1 vpl bi1 DC 2.0
Q2 vpl inp e2 2N3904
QI2 e2 bi2 ei2 2N3904
RI2 ei2 vnl {p['ri']}
VI2 bi2 vnl DC 2.0
Q3 c3 e1 x3 2N3904
R3 x3 inn {p['rx']}
Q4 c4 e2 x4 2N3906
R4 x4 inn {p['rx']}
* high-voltage cascodes
VCN bcn 0 DC 6
XQ5 m1 bcn c3 {p['hvn']}
VCP bcp 0 DC -6
XQ6 m2 bcp c4 {p['hvp']}
* high-voltage current mirrors into the bias spreader
XQ7 m1 m1 em7 {p['hvp']}
RM7 vp em7 {p['rm']}
XQ8 bp m1 em8 {p.get('vcp', p['hvp'])}
RM8 vp em8 {p['rm']}
XQ9 m2 m2 em9 {p['hvn']}
RM9 em9 vn {p['rm']}
XQ10 bn m2 em10 {p.get('vcn', p['hvn'])}
RM10 em10 vn {p['rm']}
{output_stage(p, qn, qp)}.ends
"""


# Design C: an op amp (TI THS3001, current feedback) at a closed-loop gain of about 5 replaces
# the discrete input stage; the high-impedance node, its capacitors and the output stage are
# design A's.  C1 mirrors the op amp's supply currents onto the node; C2 lets the op amp drive
# the emitters of design A's input cascodes through resistors.
OPC1_DEFAULT = dict(hvn="KSC3503", hvp="KSA1381", opamp="THS3001", vlow=15, rfb=1020, rl=276, rm=47, vcv=8,
                    rb1="2782", ilim=1, cc="3p", rd=68, cdd="1u", ro=1.0, **CLAMP)
OPC2_DEFAULT = dict(hvn="KSC3503", hvp="KSA1381", opamp="THS3001", vlow=15, rin=200, rfb=1000, rp=1130, vce=11.3, rc=100,
                    rev=33, vcv=6, rb1="2746", ilim=1, cc="3p", rd=68, cdd="1u", ro=1.0, **CLAMP)


def _cascode_junctions(vcv) -> str:
    """The collector-base junctions of the cascodes Q11 (KSA1381, CJC scaled to 11.7 pF as in
    models.py) and Q12 (KSC3503) as reverse-biased diodes between the node and the cascodes'
    bases, with the cards' CJC, VJC and MJC (diagnosis only)."""
    return (f"VCV1 vp bcv1 DC {vcv}\nVCV2 bcv2 vn DC {vcv}\n"
            "DJ11 bp bcv1 DJKSA1381\nDJ12 bcv2 bn DJKSC3503\n"
            ".model DJKSA1381 D(IS=1e-30 CJO=11.7p VJ=0.541 M=0.329 FC=0.5)\n"
            ".model DJKSC3503 D(IS=1e-30 CJO=8.2p VJ=0.75 M=0.31 FC=0.5)\n")


def _opc2_cascodes(p: dict) -> str:
    """Design A's VAS cascodes in C2.  Option 'cascode' (diagnosis only): 'linear' replaces them
    by an exact transfer of the VAS currents onto bp and bn plus fixed capacitors equal to their
    collector-base capacitance at the operating point; 'junction' keeps the exact transfer but
    gives the capacitance its voltage dependence (reverse-biased junctions)."""
    mode = p.get("cascode", "real")
    if mode == "real":
        return (f"VCV1 vp bcv1 DC {p['vcv']}\nXQ11 bp bcv1 k1 {p.get('vcp', p['hvp'])}\n"
                f"VCV2 bcv2 vn DC {p['vcv']}\nXQ12 bn bcv2 k2 {p.get('vcn', p['hvn'])}\n")
    vk = 120 - float(p['vcv']) + 0.7
    s = f"VK1 k1 0 DC {vk:g}\nFK1 vp bp VK1 1\nVK2 k2 0 DC {-vk:g}\nFK2 bn vn VK2 -1\n"
    if mode == "linear":
        return s + "CQ11 bp 0 2.02p\nCQ12 bn 0 1.73p\n"
    if mode == "junction":
        return s + _cascode_junctions(p['vcv'])
    raise ValueError(mode)


def _opc1_path(p: dict) -> str:
    """The path from the op amp's supply pins to the node.  The default is the real circuit.
    The 'path' option replaces parts of it with ideal elements, for diagnosis only:
      'ideal_mirror'  the high-voltage mirrors become exact current copiers (F sources);
      'ideal_shift'   the op amp runs from fixed +-14.3 V sources whose currents are copied
                      exactly onto the cascodes' emitters (no level shifters, no mirrors);
      'ideal_all'     as 'ideal_shift', but copied straight onto bp and bn, the cascodes
                      replaced by fixed capacitors equal to their collector-base capacitance;
      'output_sense'  the op amp runs from fixed sources and its output current, sensed in
                      series with its output, is copied onto bp (plus the idle current), so
                      that any op-amp model, also one without supply currents, can be used.
    'rbleed' adds a resistor across the op amp's supply pins and 'rpd' a pull-down from its
    output to its negative supply pin (both for diagnosis)."""
    path = p.get("path", "real")
    s = ""
    if p.get("rbleed"):
        s += f"RBL up un {p['rbleed']}\n"
    if p.get("rpd"):
        s += f"RPD uo un {p['rpd']}\n"
    cascodes = (f"* cascodes onto the node (bases VCV inside the rails)\nVCV1 vp bcv1 DC {p['vcv']}\n"
                f"XQ11 bp bcv1 k1 {p.get('vcp', p['hvp'])}\nVCV2 bcv2 vn DC {p['vcv']}\n"
                f"XQ12 bn bcv2 k2 {p.get('vcn', p['hvn'])}\n")
    fixed = "VUPS up 0 DC 14.33\nVUNS un 0 DC -14.35\n"
    caps = "CQ11 bp 0 2.0p\nCQ12 bn 0 1.73p\n"
    if path == "real":
        s += (f"* common-base level shifters carrying the op amp's supply currents\n"
              f"XQS1 m1 vpl up {p['hvn']}\nXQS2 m2 vnl un {p['hvp']}\n"
              f"* high-voltage current mirrors\nXQM1 m1 m1 em1 {p['hvp']}\nRM1 vp em1 {p['rm']}\n"
              f"XQM2 k1 m1 em2 {p['hvp']}\nRM2 vp em2 {p['rm']}\nXQM3 m2 m2 em3 {p['hvn']}\nRM3 em3 vn {p['rm']}\n"
              f"XQM4 k2 m2 em4 {p['hvn']}\nRM4 em4 vn {p['rm']}\n") + cascodes
    elif path == "ideal_mirror":
        s += (f"XQS1 m1 vpl up {p['hvn']}\nXQS2 m2 vnl un {p['hvp']}\n"
              "VSM1 vp m1 DC 1\nFM2 vp k1 VSM1 1\nVSM3 m2 vn DC 1\nFM4 k2 vn VSM3 1\n") + cascodes
    elif path == "ideal_shift":
        s += fixed + "FS1 vp k1 VUPS -1\nFS2 k2 vn VUNS 1\n" + cascodes
    elif path == "ideal_all":
        s += fixed + "FS1 vp bp VUPS -1\nFS2 bn vn VUNS 1\n" + caps
    elif path == "output_sense":
        s += fixed + "VOS uoi uo DC 0\nFO vp bp VOS 1\nIQ1 vp bp DC 6m\nIQ2 bn vn DC 6m\n" + caps
    elif path == "ideal_all_nlc":
        # as 'ideal_all', but the cascodes' collector-base capacitance is kept with its voltage
        # dependence: reverse-biased junctions with the cards' CJC, VJC, MJC, to the same bases
        s += (fixed + "FS1 vp bp VUPS -1\nFS2 bn vn VUNS 1\n" + _cascode_junctions(p['vcv']))
    elif path in ("split_A", "split_B"):
        # the op amp's output current i, sensed in series with its output, is split between the
        # two real cascodes in class A (12 mA + i/2 and 12 mA - i/2) or in class B (12 mA plus
        # the positive half of i, and 12 mA plus the negative half), as the THS3001's own output
        # stage splits it; same idle current, same cascodes, only the split differs
        if path == "split_A":
            s += fixed + "VOS uoi uo DC 0\nBK1 vp k1 I=12m+i(VOS)/2\nBK2 k2 vn I=12m-i(VOS)/2\n" + cascodes
        else:
            s += fixed + "VOS uoi uo DC 0\nBK1 vp k1 I=12m+max(i(VOS),0)\nBK2 k2 vn I=12m+max(-i(VOS),0)\n" + cascodes
    else:
        raise ValueError(path)
    return s


def opc1(p: dict, qn: str, qp: str) -> str:
    """C1: the op amp's non-inverting input is the amplifier's input, its inverting input the
    RF/RG junction (inn) with the local feedback RFB from its own output; RL to ground turns the
    output voltage into output current.  The op amp's supply pins are fed through common-base
    level shifters (QS1, QS2, bases on the +-15 V rails), whose collector currents are mirrored
    onto the node (QM1/QM2 from +120 V, QM3/QM4 from -120 V) through design A's cascodes.  The
    node therefore receives I(V+) - I(V-), the op amp's output current."""
    out = "uoi" if p.get("path") in ("output_sense", "split_A", "split_B") else "uo"
    return (OPID if p['opamp'] == "OPID" else "") + f"""
.subckt HVA inp inn outi vp vn vpl vnl
XU1 inp inn up un {out} {p['opamp']}
RFB uo inn {p['rfb']}
RL uo 0 {p['rl']}
{_opc1_path(p)}{output_stage(p, qn, qp)}.ends
"""


# An idealised op amp with the THS3001's pin order, for diagnosis only: the first-order OPBEH
# model with 1.2 GHz of gain-bandwidth product and no slew limit worth the name.
OPID = """
.subckt OPID 1 2 3 4 5
XI 1 2 5 3 4 OPBEH params: GBW=1.2g SR=1e11 AOL=1e5 ROUT=1
.ends
"""


def opc2(p: dict, qn: str, qp: str) -> str:
    """C2: the amplifier's input reaches the op amp's inverting input through RIN (local feedback
    RFB), and its non-inverting input takes the RF/RG junction, because the converter inverts:
    the op amp's output drives the emitters of design A's input cascodes Q5 and Q7 through RP and
    RN, so a rising output voltage takes current from Q5 and gives it to Q7; RC1/RC3 and design
    A's VAS (Q9/Q10 with REV, cascodes Q11/Q12) carry it to the node."""
    return (OPID if p['opamp'] == "OPID" else "") + f"""
.subckt HVA inp inn outi vp vn vpl vnl
XU1 inn ni vpl vnl uo {p['opamp']}
RIN inp ni {p['rin']}
RFB uo ni {p['rfb']}
* converter: the op amp drives the input cascodes' emitters
VCN bcn 0 DC {p.get('vce', 6)}
XQ5 a1 bcn e5 {p['hvn']}
RP uo e5 {p['rp']}
VCP bcp 0 DC {-float(p.get('vce', 6)):g}
XQ7 b1 bcp e7 {p['hvp']}
RN uo e7 {p['rp']}
RC1 vp a1 {p['rc']}
RC3 b1 vn {p['rc']}
* complementary VAS with cascodes, as in design A
Q9 k1 a1 e9 {p.get('lvp', '2N3906')}
REV1 vp e9 {p['rev']}
Q10 k2 b1 e10 2N3904
REV2 e10 vn {p['rev']}
{_opc2_cascodes(p)}{output_stage(p, qn, qp)}.ends
"""


DESIGNS = {
    "vfa": (vfa, VFA_DEFAULT, dict(rf=3900, rg=100)),
    "cfa": (cfa, CFA_DEFAULT, dict(rf=2200, rg=56.4)),
    "opc1": (opc1, OPC1_DEFAULT, dict(rf=7800, rg=236)),
    "opc2": (opc2, OPC2_DEFAULT, dict(rf=3900, rg=82.98)),
}


def amp_text(design: str, out_dev: str, over: dict | None = None) -> tuple[str, dict]:
    fn, p0, net = DESIGNS[design]
    p = dict(p0)
    p.update(net)
    if over:
        p.update(over)
    dev = OUTPUT_DEVICES[out_dev]
    return fn(p, dev["n"], dev["p"]), p


def rails(p: dict | None = None) -> dict:
    """The four rails; a design may raise its low-voltage rails with p['vlow'] (design C runs
    its op amp from +-15 V)."""
    r = dict(RAILS)
    if p and p.get("vlow"):
        r["vpl"], r["vnl"] = float(p["vlow"]), -float(p["vlow"])
    return r


def supplies(p: dict | None = None) -> str:
    return "".join(f"V{k.upper()} {k} 0 DC {v:g}\n" for k, v in rails(p).items())


def bench(design: str, out_dev: str, src: str, rs: float, cl: float, over: dict | None = None,
          inject: str | None = None, servo: bool = False) -> str:
    """Closed-loop bench: source -> 50-ohm terminated input -> amplifier; RF from the
    feedback point (outi, or dm when the output stage is outside the loop) to inn, RG to
    ground; RS from outi to the load node out; CL at out.  inject = 'v' or 'i' breaks the
    loop between the feedback point and RF for Middlebrook's double injection."""
    amp, p = amp_text(design, out_dev, over)
    fb = p.get("fb_tap", "outi")
    servo = servo or bool(p.get("servo"))
    s = amp + supplies(p) + src + "RTERM in 0 50\n"
    # optional op-amp input buffer between the terminated input and the amplifier
    # (LT1028-like first-order model: 75 MHz, 15 V/us), and an optional input offset of
    # the discrete amplifier (a DC source in series with its non-inverting input)
    node = "in"
    if p.get("inbuf"):
        gbw, sr = {"lt1028": ("75meg", "15e6"), "fast": ("400meg", "400e6")}[p["inbuf"]]
        s += f"XU0 in inb inb vpl vnl OPBEH params: GBW={gbw} SR={sr}\n"
        node = "inb"
    if p.get("vos"):
        s += f"VOS {node} inpo DC {p['vos']}\n"
        node = "inpo"
    pins = f"{node} inn outi vp vn vpl vnl" + (" dm" if fb in ("driver", "dual") else "")
    s += f"X1 {pins} HVA\n"
    if fb == "dual":
        # low frequencies fed back from outi through RA, high frequencies from the drivers'
        # midpoint dm through CA; the two meet at fbx, which drives RF
        s += f"RA outi fbx {p['ra']}\nCA dm fbx {p['ca']}\n"
        fbp = "fbx"
    else:
        fbp = "dm" if fb == "driver" else "outi"
    if inject == "v":
        s += f"VINJ fbn {fbp} DC 0 AC 1\nVM2 fbn fbn2 DC 0\nRF fbn2 inn {p['rf']}\n"
    elif inject == "i":
        s += f"VINJ fbn {fbp} DC 0\nIINJ 0 fbn DC 0 AC 1\nVM2 fbn fbn2 DC 0\nRF fbn2 inn {p['rf']}\n"
    else:
        s += f"RF {fbp} inn {p['rf']}\n"
    s += f"RG inn 0 {p['rg']}\n"
    if p.get("rz"):
        s += f"RZ outi zz {p['rz']}\nCZ zz 0 {p['cz']}\n"
    if p.get("cf"):
        s += f"CF {fbp} inn {p['cf']}\n"
    s += f"RS outi out {rs:g}\n" if rs > 0 else "RS outi out 1m\n"
    s += f"CL out 0 {cl:g}\n" if cl > 0 else "CL out 0 1f\n"
    if servo:
        # DC servo (LT1028-like op amp): the output divided by 40 (39k/1k) is compared with
        # the input by an integrator (RSI, CSI); its output injects a correction current into
        # the inverting node through RINJ.  VOSU models the op amp's own input offset.
        s += ("RD1 out sdiv 39k\nRD2 sdiv 0 1k\n"
              f"VOSU sdiv sdp DC {p.get('vos_op', 0)}\n"
              "XU1 sdp sn so vpl vnl OPBEH params: GBW=75meg SR=15e6\n"
              f"RSI in sn {p.get('rsi', '10k')}\nCSI sn so {p.get('csi', '1n')}\nRINJ so inn {p.get('rinj', '100k')}\n")
    return s


# ------------------------------------------------------------------ running
def write(folder: Path, text: str, name: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / name
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return p


def run(ng: NgSpice, deck: Path) -> list[str]:
    out = ng.run_deck(deck)
    with open(deck.with_suffix(".log"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    return [ln.strip() for ln in re.split(r"(?=std(?:out|err) )", out)
            if re.search(r"\berror\b|singular|timestep too small|no convergence|aborted", ln, re.I)][:5]


def cols(path: Path) -> np.ndarray:
    return np.loadtxt(path, skiprows=1, ndmin=2)


CTRL = "set wr_singlescale\nset wr_vecnames\n"


def rel_include_fix(text: str) -> str:
    # decks live at different depths below sim/runs, so the library folder is given by its
    # absolute path, quoted because it contains a space (the Google Drive volume offers no
    # 8.3 short names)
    lib = str(models.LIB.resolve()).replace("\\", "/")
    return re.sub(r"\.include " + re.escape(models.LIB.name) + r"/(\S+)", lambda m: f'.include "{lib}/{m.group(1)}"', text)


def deck(title: str, out_dev: str, body: str, control: str) -> str:
    return rel_include_fix(header(title, out_dev) + body + ".control\n" + CTRL + control + "\n.endc\n.end\n")


# ------------------------------------------------------------------ checks
def check_op(ng, design, out_dev, over=None, tag=""):
    folder = RUNS / "op" / f"{design}{tag}_{out_dev}"
    body = bench(design, out_dev, "VIN in 0 DC 0\n", 33, 0, over)
    ctl = ("op\nprint v(out) v(outi) v(x1.bp) v(x1.bn) i(vvp) i(vvn) i(vvpl) i(vvnl)\n"
           "print (v(x1.o1)-v(outi))/1 (v(outi)-v(x1.o2))/1\n")
    errs = run(ng, write(folder, deck(f"op {design}", out_dev, body, ctl), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    ivp, ivn, ivpl, ivnl = (val(f"i(v{k})") for k in RAILS)
    p = amp_text(design, out_dev, over)[1]
    rr = rails(p)
    p_tot = sum(abs(v * i) for v, i in zip(rr.values(), (ivp, ivn, ivpl, ivnl)))
    # the printed drop across RO1 divided by its value (1 ohm unless p['ro'] overrides it)
    io = val("(v(x1.o1)-v(outi))/1") / float(p["ro"])
    res = dict(v_out=val("v(out)"), i_vp=ivp, i_vn=ivn, i_vpl=ivpl, i_vnl=ivnl, p_total_W=p_tot,
               i_out_quiescent=io, errors=errs)
    print(f"op {design}{tag}: Vout {res['v_out']*1e3:.1f} mV, Iq(out) {io*1e3:.1f} mA, "
          f"I(+120) {abs(ivp)*1e3:.1f} mA, I(-120) {abs(ivn)*1e3:.1f} mA, P {p_tot:.2f} W", errs or "", flush=True)
    return res


def check_ac(ng, design, out_dev, over=None, tag="", rs=33.0, cls=(0, 100e-12, 300e-12, 1e-9, 10e-9),
             servo=False):
    res = {}
    for cl in cls:
        folder = RUNS / "ac" / f"{design}{tag}_{out_dev}" / f"cl{cl*1e12:g}p"
        body = bench(design, out_dev, "VIN in 0 DC 0 AC 1\n", rs, cl, over, servo=servo) + op_nodeset(ng, design, out_dev, over, rs)
        errs = run(ng, write(folder, deck(f"ac {design}", out_dev, body,
                                          "ac dec 50 1k 200meg\nwrdata ac.txt v(out) v(outi)"), "ac.cir"))
        d = cols(folder / "ac.txt")
        f = d[:, 0]
        h = d[:, 1] + 1j * d[:, 2]
        g = np.abs(h)
        g0 = g[0]
        i3 = np.nonzero(g < g0 / math.sqrt(2))[0]
        f3 = float(f[i3[0]]) if i3.size else float("nan")
        g2m = float(np.interp(2e6, f, g))
        ph2m = float(np.degrees(np.interp(2e6, f, np.unwrap(np.angle(h)))))
        res[f"{cl*1e12:g}pF"] = dict(gain_dc=float(g0), f3_Hz=f3, peak_dB=float(20 * math.log10(g.max() / g0)),
                                      gain_2MHz_dB=float(20 * math.log10(g2m / g0)), phase_2MHz_deg=ph2m,
                                      errors=errs)
        print(f"ac {design}{tag} CL={cl*1e12:g} pF: gain {g0:.3f}, f3 {f3/1e6:.2f} MHz, "
              f"peak {20*math.log10(g.max()/g0):.2f} dB, at 2 MHz {20*math.log10(g2m/g0):+.2f} dB",
              errs or "", flush=True)
    return res


_NODESET_CACHE: dict = {}


def op_nodeset(ng, design, out_dev, over=None, rs=33.0, vin0=0.0) -> str:
    """Operating point of the ordinary closed-loop bench, returned as a .nodeset line, so
    that decks with injection sources start from the same, correct DC solution (without it
    the loop decks of the voltage-feedback design fell into a different DC state after gmin
    and source stepping failed)."""
    key = (design, out_dev, json.dumps(over, sort_keys=True, default=str), rs, vin0)
    if key in _NODESET_CACHE:
        return _NODESET_CACHE[key]
    folder = RUNS / "nodeset" / f"{design}_{out_dev}_vin{vin0:g}_{abs(hash(key)) % 10**8}"
    body = bench(design, out_dev, f"VIN in 0 DC {vin0:g}\n", rs, 0, over)
    run(ng, write(folder, deck("op for nodeset", out_dev, body, "op\nprint all"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    vals = {}
    for m in re.finditer(r"std(?:out|err) (\S+) = ([-+0-9.eE]+)", log):
        name = m.group(1)
        if "#" in name or name.startswith("i("):
            continue
        name = name[2:-1] if name.startswith("v(") else name
        vals[name] = float(m.group(2))
    text = ".nodeset " + " ".join(f"v({n})={v:.6g}" for n, v in vals.items()) + "\n" if vals else ""
    _NODESET_CACHE[key] = text
    return text


def check_loop(ng, design, out_dev, over=None, tag="", rs=33.0, cls=(0, 300e-12, 10e-9)):
    """Middlebrook double injection between the feedback point and RF:
    T_v = -v(fb point)/v(fbn), T_i = -i1/i2 with i1 = current from the amplifier side
    into fbn (= -i(VINJ)) and i2 = current from fbn into RF (= i(VM2));
    T = (T_v T_i - 1)/(T_v + T_i + 2)."""
    res = {}
    amp, p = amp_text(design, out_dev, over)
    fb = p.get("fb_tap", "outi")
    ns = op_nodeset(ng, design, out_dev, over, rs)
    for cl in cls:
        folder = RUNS / "loop" / f"{design}{tag}_{out_dev}" / f"cl{cl*1e12:g}p"
        sweep = "ac dec 50 10k 1g\n"
        bv = bench(design, out_dev, "VIN in 0 DC 0\n", rs, cl, over, inject="v") + ns
        bi = bench(design, out_dev, "VIN in 0 DC 0\n", rs, cl, over, inject="i") + ns
        # the node on the amplifier side of the injection source (all top-level nodes)
        vname = {"driver": "v(dm)", "dual": "v(fbx)"}.get(fb, "v(outi)")
        errs = run(ng, write(folder, deck("loop v", out_dev, bv, sweep + f"wrdata tv.txt {vname} v(fbn)"), "tv.cir"))
        errs += run(ng, write(folder, deck("loop i", out_dev, bi, sweep + "wrdata ti.txt i(vinj) i(vm2)"), "ti.cir"))
        dv = cols(folder / "tv.txt")
        di = cols(folder / "ti.txt")
        f = dv[:, 0]
        tv = -(dv[:, 1] + 1j * dv[:, 2]) / (dv[:, 3] + 1j * dv[:, 4])
        i1 = -(di[:, 1] + 1j * di[:, 2])
        i2 = di[:, 3] + 1j * di[:, 4]
        ti = -i1 / i2
        t = (tv * ti - 1) / (tv + ti + 2)
        mag = np.abs(t)
        ph = np.degrees(np.unwrap(np.angle(t)))
        ic = np.nonzero(mag < 1)[0]
        fx = float(f[ic[0]]) if ic.size else float("nan")
        pm = float(180 + ph[ic[0]]) if ic.size else float("nan")
        while pm > 180:
            pm -= 360
        # gain margin: |T| where the phase first reaches -180 deg
        i180 = np.nonzero(ph <= -180)[0]
        gm = float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf")
        res[f"{cl*1e12:g}pF"] = dict(f_cross_Hz=fx, pm_deg=pm, gm_dB=gm, t_dc_dB=float(20 * math.log10(mag[0])),
                                      errors=errs)
        np.savetxt(folder / "loop_gain.txt", np.column_stack([f, mag, ph]), header="f |T| phase_deg")
        print(f"loop {design}{tag} CL={cl*1e12:g} pF: T(10 kHz) {20*math.log10(mag[0]):.1f} dB, crossover "
              f"{fx/1e6:.2f} MHz, PM {pm:.1f} deg, GM {gm:.1f} dB", errs or "", flush=True)
    return res


def check_step(ng, design, out_dev, over=None, tag="", rs=33.0, cls=(0, 300e-12, 1e-9), amp=2.5, servo=False):
    res = {}
    for cl in cls:
        folder = RUNS / "step" / f"{design}{tag}_{out_dev}" / f"cl{cl*1e12:g}p"
        src = f"VIN in 0 DC 0 PULSE(-{amp:g} {amp:g} 200n 1n 1n 1.8u 4u)\n"
        body = bench(design, out_dev, src, rs, cl, over, servo=servo) + op_nodeset(ng, design, out_dev, over, rs, vin0=-amp)
        errs = run(ng, write(folder, deck(f"step {design}", out_dev, body,
                                          "tran 0.2n 4.2u 0 0.2n\nwrdata step.txt v(out) v(outi) v(in)"), "step.cir"))
        d = cols(folder / "step.txt")
        t, vo = d[:, 0], d[:, 1]
        out = {}
        for edge, t0, t1 in (("rise", 0.2e-6, 2.0e-6), ("fall", 2.0e-6, 4.0e-6)):
            m = (t >= t0) & (t <= t1)
            tt, vv = t[m], vo[m]
            v_start = float(np.median(vo[(t > t0 - 0.15e-6) & (t < t0 - 0.01e-6)]))
            v_end = float(np.median(vv[-int(len(vv) * 0.1):]))
            dv = v_end - v_start
            lo, hi = v_start + 0.1 * dv, v_start + 0.9 * dv
            if dv > 0:
                k10 = np.nonzero(vv >= lo)[0]
                k90 = np.nonzero(vv >= hi)[0]
                over_pct = float((vv.max() - v_end) / abs(dv) * 100)
            else:
                k10 = np.nonzero(vv <= lo)[0]
                k90 = np.nonzero(vv <= hi)[0]
                over_pct = float((v_end - vv.min()) / abs(dv) * 100)
            tr = float(tt[k90[0]] - tt[k10[0]]) if k10.size and k90.size else float("nan")
            sr = float(np.max(np.abs(np.gradient(vv, tt))))
            # settling to 1 % of the step
            band = 0.01 * abs(dv)
            outside = np.nonzero(np.abs(vv - v_end) > band)[0]
            ts = float(tt[outside[-1]] - t0) if outside.size else 0.0
            out[edge] = dict(v_start=v_start, v_end=v_end, t_10_90_ns=tr * 1e9, slew_V_per_us=sr / 1e6,
                             overshoot_pct=over_pct, settle_1pct_ns=ts * 1e9)
        out["errors"] = errs
        res[f"{cl*1e12:g}pF"] = out
        r, fl = out["rise"], out["fall"]
        print(f"step {design}{tag} CL={cl*1e12:g} pF: {r['v_start']:.1f}->{r['v_end']:.1f} V, "
              f"10-90 {r['t_10_90_ns']:.0f}/{fl['t_10_90_ns']:.0f} ns, max slew {r['slew_V_per_us']:.0f}/"
              f"{fl['slew_V_per_us']:.0f} V/us, overshoot {r['overshoot_pct']:.1f}/{fl['overshoot_pct']:.1f} %, "
              f"1% settle {r['settle_1pct_ns']:.0f}/{fl['settle_1pct_ns']:.0f} ns", errs or "", flush=True)
    return res


def period_powers(d, f0, t_settle, ro, vp, n=500):
    """The NPN output transistor's mean dissipation in each stored period, for the settling
    check of check_sine.  Each period is resampled onto n points, so that periods which are not a
    whole number of storage steps long (1.5 and 3 MHz against the 2 ns grid) are averaged alike;
    raw samples gave windows of alternately 166 and 167 points at 3 MHz, and the first and last
    windows then differed by about 2 % in a waveform that repeats exactly."""
    t = d[:, 0]
    out = []
    for k in range(SINE_KEEP):
        tk = t_settle + (k + np.arange(n) / n) / f0
        v1 = np.interp(tk, t, d[:, 3])
        vi = np.interp(tk, t, d[:, 2])
        out.append(float(np.mean((vp - v1) * (v1 - vi) / ro)))
    return out


def check_sine(ng, design, out_dev, over=None, tag="", rs=33.0, cls=(0, 300e-12), f0=2e6, amp=2.5,
               max_step=None, settle=None):
    """Full-power sine: steady state over the last four periods, after SINE_SETTLE; THD from
    the FFT; output-transistor dissipation from the emitter-resistor currents.  'settled'
    compares the NPN output transistor's dissipation in the first and last stored periods."""
    res = {}
    p = amp_text(design, out_dev, over)[1]
    ro = float(p["ro"])
    rr = rails(p)
    for cl in cls:
        folder = RUNS / "sine" / f"{design}{tag}_{out_dev}" / f"cl{cl*1e12:g}p_{f0/1e6:g}MHz"
        t_end, tran = sine_tran(f0, max_step, settle)
        t_settle = settle if settle else SINE_SETTLE
        body = (bench(design, out_dev, f"VIN in 0 DC 0 SIN(0 {amp:g} {f0:g})\n", rs, cl, over)
                + op_nodeset(ng, design, out_dev, over, rs) + INTERP)
        ctl = (tran + "wrdata sine.txt v(out) v(outi) v(x1.o1) v(x1.o2) i(vvp) i(vvn) i(vvpl) i(vvnl)")
        errs = run(ng, write(folder, deck(f"sine {design}", out_dev, body, ctl), "sine.cir"))
        d = cols(folder / "sine.txt")
        t = d[:, 0]
        t0 = t_end - 4 / f0
        n = 4096
        tu = np.linspace(t0, t_end, n, endpoint=False)
        vo = np.interp(tu, t, d[:, 1])
        voi = np.interp(tu, t, d[:, 2])
        vo1 = np.interp(tu, t, d[:, 3])
        vo2 = np.interp(tu, t, d[:, 4])
        ivp, ivn, ivpl, ivnl = (np.interp(tu, t, d[:, k]) for k in (5, 6, 7, 8))
        spec = np.abs(np.fft.rfft(vo)) * 2 / n
        a1 = spec[4]
        harm = [spec[4 * k] for k in range(2, 11)]
        thd = math.sqrt(sum(h * h for h in harm)) / a1
        i_out = (voi - vo) / rs if rs > 0 else None
        ie1 = (vo1 - voi) / ro
        ie2 = (voi - vo2) / ro
        p15 = float(np.mean((rr["vp"] - vo1) * ie1))
        p16 = float(np.mean((vo2 - rr["vn"]) * ie2))
        p_sup = float(np.mean(-(rr["vp"] * ivp + rr["vn"] * ivn + rr["vpl"] * ivpl + rr["vnl"] * ivnl)))
        pk15 = float(np.max((rr["vp"] - vo1) * ie1))
        per_p = period_powers(d, f0, t_settle, ro, rr["vp"])
        settled = abs(per_p[-1] - per_p[0]) <= 0.01 * abs(per_p[-1]) + 0.05
        res[f"{cl*1e12:g}pF"] = dict(amp_out_V=float(a1), thd_pct=thd * 100,
                                      i_out_peak_A=float(np.max(np.abs(i_out))) if i_out is not None else None,
                                      p_out_npn_W=p15, p_out_pnp_W=p16, p_supply_W=p_sup, peak_inst_npn_W=pk15,
                                      p_npn_first_last_W=(per_p[0], per_p[-1]), settled=bool(settled), errors=errs)
        print(f"sine {design}{tag} CL={cl*1e12:g} pF {f0/1e6:g} MHz: amplitude {a1:.1f} V, THD {thd*100:.3f} %, "
              f"Ipk {np.max(np.abs(i_out)):.3f} A, P(out NPN/PNP) {p15:.1f}/{p16:.1f} W, P(supply) {p_sup:.1f} W, "
              f"peak NPN {pk15:.1f} W" + ("" if settled else f"  NOT SETTLED: NPN {per_p[0]:.2f} -> {per_p[-1]:.2f} W"),
              errs or "", flush=True)
    return res


def check_noise(ng, design, out_dev, over=None, tag="", rs=33.0, cl=0.0):
    folder = RUNS / "noise" / f"{design}{tag}_{out_dev}"
    body = bench(design, out_dev, "VIN in 0 DC 0 AC 1\n", rs, cl, over) + op_nodeset(ng, design, out_dev, over, rs)
    ctl = "noise v(out) VIN dec 20 10 100meg\nsetplot noise1\nwrdata noise.txt onoise_spectrum"
    errs = run(ng, write(folder, deck(f"noise {design}", out_dev, body, ctl), "noise.cir"))
    d = cols(folder / "noise.txt")
    f, en = d[:, 0], d[:, 1]
    res = {}
    for fmax in (1e6, 10e6, 100e6):
        m = f <= fmax
        res[f"vrms_to_{fmax/1e6:g}MHz"] = float(math.sqrt(np.trapezoid(en[m] ** 2, f[m])))
    res["en_out_1MHz_nV"] = float(np.interp(1e6, f, en) * 1e9)
    res["errors"] = errs
    print(f"noise {design}{tag}: e_n(out) at 1 MHz {res['en_out_1MHz_nV']:.0f} nV/rtHz, "
          f"{res['vrms_to_10MHz']*1e3:.3f} mV rms to 10 MHz, {res['vrms_to_100MHz']*1e3:.3f} mV rms to 100 MHz",
          errs or "", flush=True)
    return res


CHECKS = dict(op=check_op, ac=check_ac, loop=check_loop, step=check_step, sine=check_sine, noise=check_noise)


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    check = args[0]
    designs = args[1:] or list(DESIGNS)
    out_dev = "mje15034"
    m = [a for a in designs if a.startswith("dev=")]
    if m:
        out_dev = m[0][4:]
        designs = [a for a in designs if not a.startswith("dev=")]
    models.prepare()
    ng = NgSpice()
    RESULTS.mkdir(parents=True, exist_ok=True)
    todo = list(CHECKS) if check == "all" else [check]
    for c in todo:
        allres = {}
        for d in designs:
            allres[d] = CHECKS[c](ng, d, out_dev)
        with open(RESULTS / f"{c}_{out_dev}.json", "w", encoding="utf-8", newline="\n") as fh:
            json.dump(allres, fh, indent=1)


if __name__ == "__main__":
    main()


# ------------------------------------------------------------------ small-signal dissipation
# collector and emitter nodes of each high-voltage small-signal transistor (subcircuit names;
# 'vp'/'vn' are the top-level rails)
SS_DEVICES = {
    "vfa": {"XQ5 input cascode": ("a1", "c1"), "XQ6 input cascode": ("a2", "c2"),
            "XQ7 input cascode": ("b1", "c3"), "XQ8 input cascode": ("b2", "c4"),
            "XQ11 VAS cascode": ("bp", "k1"), "XQ12 VAS cascode": ("bn", "k2"),
            "XQ13 driver": ("vp", "d1"), "XQ14 driver": ("vn", "d2")},
    "cfa": {"XQ5 input cascode": ("m1", "c3"), "XQ6 input cascode": ("m2", "c4"),
            "XQ7 mirror input": ("m1", "em7"), "XQ8 mirror output": ("bp", "em8"),
            "XQ9 mirror input": ("m2", "em9"), "XQ10 mirror output": ("bn", "em10"),
            "XQ13 driver": ("vp", "d1"), "XQ14 driver": ("vn", "d2")},
}


def _vname(node):
    return f"v({node})" if node in ("vp", "vn") else f"v(x1.{node})"


def check_ss_power(ng, design, out_dev, over=None, tag="", rs=47.0, cl=300e-12, f0=2e6, amp=2.5):
    """Average dissipation of every high-voltage small-signal transistor, at idle and with a
    full-scale sine (last four periods, after SINE_SETTLE), from its collector current and V_CE."""
    devs = dict(SS_DEVICES[design])
    if over and int(over.get("n_drv", 1)) > 1:
        devs["XQ13 driver"] = ("vp", "d1a")
        devs["XQ13B driver"] = ("vp", "d1b")
        devs["XQ14 driver"] = ("vn", "d2a")
        devs["XQ14B driver"] = ("vn", "d2b")
    names = list(devs)
    vecs = []
    for n in names:
        q = n.split()[0].lower()
        c, e = devs[n]
        vecs += [f"@q.x1.{q}.q1[ic]", _vname(c), _vname(e)]
    uniq = list(dict.fromkeys(vecs))
    res = {}
    for case, src, ctl in (
            ("idle", "VIN in 0 DC 0\n", "op\n"),
            ("sine", f"VIN in 0 DC 0 SIN(0 {amp:g} {f0:g})\n", sine_tran(f0)[1])):
        folder = RUNS / "sspower" / f"{design}{tag}_{out_dev}" / case
        body = bench(design, out_dev, src, rs, cl, over) + op_nodeset(ng, design, out_dev, over, rs) + INTERP
        control = "save " + " ".join(uniq) + "\n" + ctl + "wrdata p.txt " + " ".join(uniq)
        errs = run(ng, write(folder, deck(f"sspower {design} {case}", out_dev, body, control), "p.cir"))
        d = cols(folder / "p.txt")
        if case == "idle":
            row = {v: d[0, 1 + k] for k, v in enumerate(uniq)}
            vals = {}
            for n in names:
                q = n.split()[0].lower()
                c, e = devs[n]
                ic = row[f"@q.x1.{q}.q1[ic]"]
                vals[n] = (row[_vname(c)] - row[_vname(e)]) * ic
        else:
            t = d[:, 0]
            m = t > t[-1] - 4 / f0
            tt = t[m]
            vals = {}
            for n in names:
                q = n.split()[0].lower()
                c, e = devs[n]
                ic = d[m, 1 + uniq.index(f"@q.x1.{q}.q1[ic]")]
                vce = d[m, 1 + uniq.index(_vname(c))] - d[m, 1 + uniq.index(_vname(e))]
                vals[n] = float(np.trapezoid(vce * ic, tt) / (tt[-1] - tt[0]))
        res[case] = {k: float(v) for k, v in vals.items()}
        res[case + "_errors"] = errs
    print(f"small-signal dissipation {design}{tag} (idle / 2 MHz full swing into {cl*1e12:g} pF):", flush=True)
    for n in names:
        print(f"   {n:20s} {res['idle'][n]:6.2f} W / {res['sine'][n]:6.2f} W", flush=True)
    return res
