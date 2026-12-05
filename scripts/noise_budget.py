"""Noise of design A: an analytical budget of every source, checked against ngspice's own breakdown.

Usage:  python noise_budget.py [ideal|50ohm|both]      (default: both)

What it computes
----------------
For each group of noise sources, its spectral density referred to the amplifier's input (the
non-inverting input), from closed forms evaluated at the simulated operating point, and the same
group's contribution at the output from ngspice's noise analysis, which reports every noise
generator separately when its pts_per_summary argument is given.  The analytical densities are
carried to the output through the simulated closed-loop gain |H(f)| = |v(out)/v(in)|.  Results go to
sim/results/noise_budget.json and the console; the figure is made by make_noise_figure.py.

Two source conditions: 'ideal', the bench of hvamp_sim.check_noise (the input driven by an ideal
source, which shorts the 50 ohm termination, as in the note's Table 5), and '50ohm', a 50 ohm
generator into the 50 ohm termination, so that the input sees 25 ohm.

The analytical budget (the note derives each line; numbers are design A's)
--------------------------------------------------------------------------
Design A has two complementary halves.  Each half's input pair turns the input difference into a
current in one collector load R_C (Q1's or Q3's), and the voltage across R_C drives that half's
voltage-amplifier transistor.  A noise source of the half is referred to the input through the
half's transconductance g_m1 = 1/(2 (r_e + R_E)) (from the differential input to Q1's collector
current, Eq. (20)).  Both halves drive the node with equal weight, so a source in one half is seen at
the input with half its own input-referred value, and the two halves' contributions add in power:
    S = (S_half,N + S_half,P) / 4.
k is Boltzmann's constant, T = 300.15 K (ngspice's 27 C), q the electron's charge, V_T = kT/q.
 1. Feedback network: 4kT (R_F || R_G).
 2. Source and termination: 4kT R_s, R_s = 25 ohm for a 50 ohm generator into 50 ohm, 0 for the
    ideal source.
 3. Emitter resistors: each pair has two R_E in its differential loop, 2 x 4kT R_E, so the four
    resistors give (2 x 4kT R_E + 2 x 4kT R_E)/4 = 4kT R_E.
 4-6. Input transistors.  The two pairs share both inputs, so their noise is solved with both pairs
    present (the nodal solution behind these lines is in scripts_archive/noise_derivations/
    pair_noise_mna.py).  With beta = g_m r_pi, the equivalent input voltage of each source is:
      r_bb's thermal noise:                           1/2 of it, for every transistor;
      base shot noise of the output-side transistor (Q1, Q3, whose collector drives the VAS):
          R_1 = [(R_E + R_s)(beta + 1) + r_bb (beta/2 + 1) + R_inv + r_pi/2] / (beta + 1)
              ~ R_E + R_s + r_bb/2   (112 ohm: its base current returns through the emitter resistors);
      base shot noise of the inverting-side transistor (Q2, Q4):
          R_2 = beta (2 R_inv + r_bb - r_e) / (2 (beta + 1)) ~ R_inv + (r_bb - r_e)/2   (106 ohm);
      collector shot noise of the output-side transistor:
          C_1 = [(R_E + R_s)(beta + 1) + r_bb (beta/2 + 1) + R_inv + r_pi (beta/2 + 1)] / (beta (beta + 1))
              ~ r_e/2 + (R_E + R_s + r_bb/2)/beta;
      collector shot noise of the inverting-side transistor:
          C_2 = (2 R_inv + r_bb + r_pi) / (2 (beta + 1)) ~ r_e/2 + (R_inv + r_bb/2)/beta.
    So S = sum over the four of [4kT r_bb/4 + 2q I_B R_1,2^2 + 2q I_C C_1,2^2].
 7. Tail sources: the tail current's noise splits equally between the pair's transistors, and
    Q1's half reaches the voltage amplifier, so a tail noise current i_t is referred to the input as
    i_t (r_e + R_E) for its half.  For the degenerated tail with its base held by an ideal reference
    (scripts_archive/noise_derivations/tail_vas_noise.py), with D = R_T (beta + 1) + r_bb + r_pi:
      i_t^2 = 4kT (R_T + r_bb) (beta/D)^2 + 2q I_B [beta (R_T + r_bb)/D]^2 + 2q I_C [(R_T + r_bb + r_pi)/D]^2,
    i.e. the resistor and the base resistance, the base shot noise amplified by about
    (R_T + r_bb)/(R_T + r_e) = 1.27, and the collector shot noise divided by the degeneration.  The
    references themselves are ideal in the simulation; a filtered reference adds its filter
    resistor's noise in series with r_bb,t.
 8. Collector loads R_C (RC1, RC3): a noise current 4kT/R_C at the voltage amplifier's input, so
    2 (r_e + R_E) times that current for the half.  The loads of the inverting side (RC2, RC4) carry
    a current that drives nothing and add no noise.
 9. Voltage-amplifier stage (same derivation): referred to the node of R_C as a current,
      i_v^2 = 4kT (R_EV + r_bb)/R_C^2 + 2q I_B (1 + (R_EV + r_bb)/R_C)^2
              + 2q I_C [(R_EV + R_C + r_bb + r_pi)/(R_C beta)]^2.
10. Input cascodes (Q5, Q7, the signal side): their base current's shot noise leaves the signal
    current, 2q I_B,5 at the node of R_C.
11. Voltage-amplifier cascodes (Q11, Q12): their base current noise reaches the node directly and is
    referred to the input by the whole transconductance G_m of Eq. (21).
12. Output stage: the drivers draw their base current (about 0.16 mA each) from the node, so its
    shot noise is a node current referred to the input by G_m, as for the VAS cascodes; the other
    output-stage sources are divided by the loop gain.  R_S adds sqrt(4kT x 47 ohm) = 0.88 nV/rtHz at
    the output.

1/f noise (not in the transistor cards, whose KF is zero or absent)
-------------------------------------------------------------------
The data sheets give the noise figure against frequency only at 1 mA or less, with a 200 ohm source:
  2N3904 (onsemi 2N3903-D, Figure 9, p. 5), 1.0 mA: 12.0 dB at 100 Hz, 5.1 dB at 1 kHz, 2.75 dB at
         100 kHz; 0.5 mA: 7.6 dB, 3.8 dB and 2.6 dB;
  2N3906 (onsemi/Fairchild 2N3906 Rev. 1.2.2, Figure 7, printed p. 5), 1.0 mA: 5.0 dB at 100 Hz,
         3.0 dB at 1 kHz, 2.05 dB on its plateau.
The excess over the plateau, S_x = (10^(NF/10) - 10^(NF_plateau/10)) 4kT R_S, is the 1/f noise at the
input; at 1 mA it is 4.6e-17 V^2/Hz at 100 Hz for the 2N3904 (falling as 1/f to 1 kHz) and
5.2e-18 V^2/Hz for the 2N3906.  It grows from 0.5 mA to 1 mA as I_C^1.83 (2N3904), which marks it
as the base current's flicker noise, the dominant 1/f mechanism of bipolar transistors.  Taken as a
base current noise flowing in R_S + r_bb (220 ohm), it is S_ib = S_x/(220 ohm)^2 at 1 mA.  Each
transistor's flicker then enters the amplifier exactly as its base current's shot noise does, so the
budget scales each white base-current term by S_ib/(2 q I_B).  The design's transistors run at
7-19 mA, beyond the measured range, so the extrapolation is bounded: S_ib grows as (I_C/1 mA)^g with
g = 1 (lower) or g = 1.83 (upper, the 2N3904's measured slope).  The cascodes and drivers
(KSC3503, KSA1381) have no published noise curves and are left out of the 1/f estimate.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import numpy as np

import hvamp_sim as H
import models

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "sim" / "results"
RUNS = ROOT / "sim" / "runs" / "noise_budget"

K_B = 1.380649e-23
Q_E = 1.602176634e-19
T = 300.15
VT = K_B * T / Q_E
DESIGN_A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
RS_OUT = 47.0
R = dict(re=100.0, rc=100.0, rt=66.5, rev=33.0, rf=3900.0, rg=100.0)
RBB = {"2N3904": 20.0, "2N3906": 20.0}          # the cards' RB (sim/models/_lib/lv_models.lib)


def _excess(nf_db, plateau_db, rs=200.0):
    return (10 ** (nf_db / 10) - 10 ** (plateau_db / 10)) * 4 * K_B * T * rs


# base current flicker at 1 mA and 100 Hz, A^2/Hz (module docstring, "1/f noise")
S_IB_100HZ_1MA = {"2N3904": _excess(12.0, 2.75) / 220.0 ** 2, "2N3906": _excess(5.0, 2.05) / 220.0 ** 2}
FLICKER_SLOPES = (1.0, 1.83)
TYPE = {"Q1": "2N3904", "Q2": "2N3904", "QTN": "2N3904", "Q10": "2N3904",
        "Q3": "2N3906", "Q4": "2N3906", "QTP": "2N3906", "Q9": "2N3906"}

# devices whose operating point the budget needs: name in the deck -> ngspice instance path
DEVICES = {"Q1": "q.x1.q1", "Q2": "q.x1.q2", "Q3": "q.x1.q3", "Q4": "q.x1.q4", "QTN": "q.x1.qtn",
           "QTP": "q.x1.qtp", "Q9": "q.x1.q9", "Q10": "q.x1.q10", "Q5": "q.x1.xq5.q1", "Q7": "q.x1.xq7.q1",
           "Q11": "q.x1.xq11.q1", "Q12": "q.x1.xq12.q1", "Q13": "q.x1.xq13.q1", "Q14": "q.x1.xq14.q1"}

# resistors that carry DC in the signal path: name -> ngspice instance path (for their excess noise)
RESISTORS = {"RE1": "r.x1.re1", "RE2": "r.x1.re2", "RE3": "r.x1.re3", "RE4": "r.x1.re4",
             "RC1": "r.x1.rc1", "RC3": "r.x1.rc3", "RTN": "r.x1.rtn", "RTP": "r.x1.rtp",
             "REV1": "r.x1.rev1", "REV2": "r.x1.rev2"}
RVAL = {"RE1": 100.0, "RE2": 100.0, "RE3": 100.0, "RE4": 100.0, "RC1": 100.0, "RC3": 100.0,
        "RTN": 66.5, "RTP": 66.5, "REV1": 33.0, "REV2": 33.0}

# current noise (IEC 60195: rms 1/f noise voltage in one decade per volt of DC), V/V, read off the data
# sheets at the values used here (all at or below each curve's knee, except RF's 1.3 kOhm parts):
#   metal-film MELF  Vishay MMB 0207, doc. 28963 (rev. 02-Jun-2026), p. 9: 0.010 uV/V to 1 kOhm,
#                    0.011 uV/V at 1.3 kOhm;
#   thin-film chip   Vishay TNPW1206 e3, doc. 28758 (rev. 10-Apr-2026), p. 9: 0.05 uV/V;
#   thick-film chip  Vishay CRCW1206 e3, doc. 20035 (rev. 14-Apr-2026), p. 7: 0.25 uV/V to 2 kOhm.
NOISE_INDEX = {"metal-film MELF (MMB 0207)": (0.010e-6, 0.011e-6),
               "thin-film chip (TNPW1206)": (0.05e-6, 0.05e-6),
               "thick-film chip (CRCW1206)": (0.25e-6, 0.25e-6)}
V_OUT_DC = 100.0          # output held at a DC voltage, for the feedback network's excess noise
RF_PARTS = 3              # RF made of three 1.3 kOhm parts in series (Table B)

# grouping of ngspice's noise generators (vector names without the 'onoise_' prefix)
GROUPS = [
    ("feedback network", [r"^rf$", r"^rg$"]),
    ("source and termination", [r"^rterm$", r"^rsrc$"]),
    ("emitter resistors", [r"^r\.x1\.re[1-4]$"]),
    ("input transistors", [r"^q\.x1\.q[1-4]$"]),
    ("tail sources", [r"^q\.x1\.qt[np]$", r"^r\.x1\.rt[np]$"]),
    ("collector loads", [r"^r\.x1\.rc[1-4]$"]),
    ("voltage amplifier", [r"^q\.x1\.q(9|10)$", r"^r\.x1\.rev[12]$"]),
    ("cascodes", [r"^q\.x1\.xq([5-8]|11|12)\.q1$"]),
    ("output stage and RS", [r"^rs$", r"^r\.x1\.(rb1|rb2|rca|rcb|rd|ro1|ro2|rl1|rl2)$",
                             r"^q\.x1\.(qb|qc|ql1|ql2)$", r"^q\.x1\.xq1[3-6]\.q1$"]),
]


def group_of(name: str) -> str | None:
    for g, pats in GROUPS:
        if any(re.match(p, name) for p in pats):
            return g
    return None


def bench_text(ng, src: str) -> str:
    vin = "VIN in 0 DC 0 AC 1\n" if src == "ideal" else "VIN gen 0 DC 0 AC 1\nRSRC gen in 50\n"
    body = H.bench("vfa", "mje15034", vin, RS_OUT, 0.0, DESIGN_A)
    return body + H.op_nodeset(ng, "vfa", "mje15034", DESIGN_A, RS_OUT)


def operating_point(ng, src: str) -> dict:
    folder = RUNS / f"op_{src}"
    prints = " ".join(f"@{p}[ic] @{p}[ib]" for p in DEVICES.values()) + " " + " ".join(
        f"@{p}[i]" for p in RESISTORS.values())
    deck = H.deck("noise budget op", "mje15034", bench_text(ng, src), f"op\nprint {prints}")
    H.run(ng, H.write(folder, deck, "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    op = {}
    for name, path in DEVICES.items():
        vals = []
        for par in ("ic", "ib"):
            m = re.search(re.escape(f"@{path}[{par}]") + r"\s*=\s*([-+0-9.eE]+)", log)
            if not m:
                raise RuntimeError(f"no operating point for {name} ({path}[{par}]) in {folder / 'op.log'}")
            vals.append(abs(float(m.group(1))))
        op[name] = dict(ic=vals[0], ib=vals[1], beta=vals[0] / vals[1])
    for name, path in RESISTORS.items():
        m = re.search(re.escape(f"@{path}[i]") + r"\s*=\s*([-+0-9.eE]+)", log)
        if not m:
            raise RuntimeError(f"no current for {name} ({path}[i]) in {folder / 'op.log'}")
        op[name] = dict(i=abs(float(m.group(1))))
    return op


def analytical(op: dict, src: str) -> dict:
    """Input-referred white spectral density (V^2/Hz) of each group (module docstring)."""
    kT4 = 4 * K_B * T
    rs = 0.0 if src == "ideal" else 25.0
    rinv = R["rf"] * R["rg"] / (R["rf"] + R["rg"])
    re_n, re_p = VT / op["Q1"]["ic"], VT / op["Q3"]["ic"]
    w_n, w_p = 2 * (re_n + R["re"]), 2 * (re_p + R["re"])        # 1/g_m1 of each half
    s = {}
    s["feedback network"] = kT4 * rinv
    s["source and termination"] = kT4 * rs
    s["emitter resistors"] = kT4 * R["re"]
    rbb = RBB["2N3904"]
    parts = dict(rbb=0.0, ib_out=0.0, ib_inv=0.0, ic_out=0.0, ic_inv=0.0)
    base = {}                                                     # per transistor, for the 1/f estimate
    for q_out, q_inv in (("Q1", "Q2"), ("Q3", "Q4")):
        for qn, side in ((q_out, "out"), (q_inv, "inv")):
            ic, ib, beta = op[qn]["ic"], op[qn]["ib"], op[qn]["beta"]
            re_q = VT / ic
            rpi = beta * re_q
            if side == "out":
                rb_ref = ((R["re"] + rs) * (beta + 1) + rbb * (beta / 2 + 1) + rinv + rpi / 2) / (beta + 1)
                rc_ref = (((R["re"] + rs) * (beta + 1) + rbb * (beta / 2 + 1) + rinv + rpi * (beta / 2 + 1))
                          / (beta * (beta + 1)))
            else:
                rb_ref = beta * (2 * rinv + rbb - re_q) / (2 * (beta + 1))
                rc_ref = (2 * rinv + rbb + rpi) / (2 * (beta + 1))
            parts["rbb"] += kT4 * rbb / 4
            parts[f"ib_{side}"] += 2 * Q_E * ib * rb_ref ** 2
            parts[f"ic_{side}"] += 2 * Q_E * ic * rc_ref ** 2
            base[qn] = 2 * Q_E * ib * rb_ref ** 2            # input-referred base-current shot noise
    s["input transistors"] = sum(parts.values())

    def tail(qn, w):
        ic, ib, beta = op[qn]["ic"], op[qn]["ib"], op[qn]["beta"]
        rpi = beta * VT / ic
        d = R["rt"] * (beta + 1) + rbb + rpi
        ib_term = 2 * Q_E * ib * (beta * (R["rt"] + rbb) / d) ** 2
        base[qn] = 0.25 * ib_term * (w / 2) ** 2
        i2 = (kT4 * (R["rt"] + rbb) * (beta / d) ** 2 + ib_term + 2 * Q_E * ic * ((R["rt"] + rbb + rpi) / d) ** 2)
        return i2 * (w / 2) ** 2
    s["tail sources"] = 0.25 * (tail("QTN", w_n) + tail("QTP", w_p))
    i_rc2 = kT4 / R["rc"]
    s["collector loads"] = 0.25 * i_rc2 * (w_n ** 2 + w_p ** 2)

    def vas(qv, w):
        ic, ib, beta = op[qv]["ic"], op[qv]["ib"], op[qv]["beta"]
        rpi = beta * VT / ic
        ib_term = 2 * Q_E * ib * (1 + (R["rev"] + rbb) / R["rc"]) ** 2
        base[qv] = 0.25 * ib_term * w ** 2
        i2 = (kT4 * (R["rev"] + rbb) / R["rc"] ** 2 + ib_term
              + 2 * Q_E * ic * ((R["rev"] + R["rc"] + rbb + rpi) / (R["rc"] * beta)) ** 2)
        return i2 * w ** 2
    s["voltage amplifier"] = 0.25 * (vas("Q9", w_n) + vas("Q10", w_p))
    a_n = R["rc"] / (R["rev"] + VT / op["Q9"]["ic"])
    a_p = R["rc"] / (R["rev"] + VT / op["Q10"]["ic"])
    gm = a_n / w_n + a_p / w_p                                   # Eq. (21), both halves
    s["cascodes"] = (0.25 * 2 * Q_E * (op["Q5"]["ib"] * w_n ** 2 + op["Q7"]["ib"] * w_p ** 2)
                     + 2 * Q_E * (op["Q11"]["ib"] + op["Q12"]["ib"]) / gm ** 2)
    # the drivers' base current (about 0.16 mA each) is drawn from the node, so its shot noise is a
    # node current like the VAS cascodes' and is referred to the input by G_m
    s["output stage and RS"] = 2 * Q_E * (op["Q13"]["ib"] + op["Q14"]["ib"]) / gm ** 2
    # 1/f: each transistor's base-current flicker S_ib = S_IB_100HZ_1MA (I_C/1 mA)^g (100 Hz/f) enters
    # as its base-current shot noise does; A_g is the coefficient of 1/f in the input-referred density
    flick = {}
    for g in FLICKER_SLOPES:
        a = 0.0
        for qn, term in base.items():
            s_ib_1hz = S_IB_100HZ_1MA[TYPE[qn]] * (op[qn]["ic"] / 1e-3) ** g * 100.0
            a += term * s_ib_1hz / (2 * Q_E * op[qn]["ib"])
        flick[g] = a
    return dict(groups=s, parts=parts, gm=gm, re=(re_n, re_p), rinv=rinv, rs=rs, base=base, flicker=flick)


def resistor_excess(op: dict, an: dict) -> dict:
    """Current (excess) noise of the resistors that carry DC, input-referred, as the coefficient C of
    S(f) = C/f (V^2).  A resistor with noise index NI (V/V per decade) and DC voltage V has
    S = (NI V)^2/(f ln 10) in series with it; the weight w carries that voltage to the input exactly as
    it carries the resistor's thermal noise in the white budget:
      R_E:  1/4 each (the four give 4kT R_E);
      R_C, R_EV:  (r_e + R_E)^2 / R_C^2 (a series voltage v acts as a current v/R_C at the node of R_C,
                  and that current is referred by 2 (r_e + R_E) with the half's weight 1/2);
      R_T:  (beta/D)^2 (r_e + R_E)^2 / 4 (as the tail's thermal term);
      R_F:  (R_G/(R_F + R_G))^2,  R_G:  (R_F/(R_F + R_G))^2, with the output held at V_OUT_DC.
    The resistor's own corner against its thermal noise is NI^2 P/(4kT ln 10)."""
    kT4 = 4 * K_B * T
    ln10 = math.log(10.0)
    re_n, re_p = an["re"]
    half = {"RE1": None, "RE2": None, "RE3": None, "RE4": None, "RC1": re_n, "RC3": re_p,
            "RTN": ("QTN", re_n), "RTP": ("QTP", re_p), "REV1": re_n, "REV2": re_p}
    rbb = RBB["2N3904"]
    rows = {}
    for name, rval in RVAL.items():
        v = op[name]["i"] * rval
        h = half[name]
        if name.startswith("RE") and not name.startswith("REV"):
            w = 0.25
        elif name.startswith("RT"):
            qn, re_h = h
            beta, ic = op[qn]["beta"], op[qn]["ic"]
            d = R["rt"] * (beta + 1) + rbb + beta * VT / ic
            w = (beta / d) ** 2 * (re_h + R["re"]) ** 2 / 4
        else:
            w = (h + R["re"]) ** 2 / R["rc"] ** 2
        rows[name] = dict(R=rval, V=v, P=v * v / rval, w=w, parts=1)
    rf, rg = R["rf"], R["rg"]
    v_rf, v_rg = V_OUT_DC * rf / (rf + rg), V_OUT_DC * rg / (rf + rg)
    rows["RF"] = dict(R=rf, V=v_rf, P=v_rf ** 2 / rf, w=(rg / (rf + rg)) ** 2, parts=RF_PARTS)
    rows["RG"] = dict(R=rg, V=v_rg, P=v_rg ** 2 / rg, w=(rf / (rf + rg)) ** 2, parts=1)
    s_white = sum(an["groups"].values())
    out = {}
    for tech, (ni_low, ni_rf) in NOISE_INDEX.items():
        per = {}
        for name, r in rows.items():
            ni = ni_rf if name == "RF" else ni_low
            # N equal parts in series: each carries V/N, so the excess power falls as 1/N
            c = r["w"] * (ni * r["V"]) ** 2 / (ln10 * r["parts"])
            own = ni ** 2 * (r["P"] / r["parts"]) / (kT4 * ln10)
            per[name] = dict(C_V2=c, corner_amp_Hz=c / s_white, corner_own_Hz=own)
        front = sum(p["C_V2"] for k, p in per.items() if k not in ("RF", "RG"))
        fb = per["RF"]["C_V2"] + per["RG"]["C_V2"]
        out[tech] = dict(per=per, front_corner_Hz=front / s_white, feedback_corner_Hz_at_VDC=fb / s_white,
                         C_front_V2=front, C_feedback_V2=fb)
    return dict(rows=rows, tech=out, v_out_dc=V_OUT_DC)


def transfer(ng, src: str) -> tuple[np.ndarray, np.ndarray]:
    """Closed-loop gain from the generator to the output, on the noise analysis's grid; for the
    50 ohm source it includes the divider of the generator and the termination."""
    folder = RUNS / f"ac_{src}"
    node = "in" if src == "ideal" else "gen"
    deck = H.deck("noise budget ac", "mje15034", bench_text(ng, src),
                  f"ac dec 20 10 100meg\nwrdata ac.txt v(out) v(in) v({node})")
    H.run(ng, H.write(folder, deck, "ac.cir"))
    d = H.cols(folder / "ac.txt")
    f = d[:, 0]
    h_in = (d[:, 1] + 1j * d[:, 2]) / (d[:, 3] + 1j * d[:, 4])          # out / in (amplifier input)
    return f, np.abs(h_in)


def spice_noise(ng, src: str) -> dict:
    """ngspice's output noise density, total and per group of generators (V/rtHz)."""
    folder = RUNS / f"noise_{src}"
    ctl = ("noise v(out) VIN dec 20 10 100meg 1\nsetplot noise1\n"
           "wrdata noise_all.txt all")
    deck = H.deck("noise budget", "mje15034", bench_text(ng, src), ctl)
    H.run(ng, H.write(folder, deck, "noise.cir"))
    path = folder / "noise_all.txt"
    with open(path, encoding="utf-8") as fh:
        head = fh.readline().split()
    data = np.loadtxt(path, skiprows=1, ndmin=2)
    cols = {}
    for k, name in enumerate(head):
        if name == "frequency" and "frequency" in cols:
            continue
        cols.setdefault(name, data[:, k])
    f = cols["frequency"]
    total = cols["onoise_spectrum"]
    groups = {g: np.zeros_like(f) for g, _ in GROUPS}
    unassigned = {}
    for name, v in cols.items():
        if not name.startswith("onoise_") or name in ("onoise_spectrum",):
            continue
        base = name[len("onoise_"):]
        if re.search(r"_(rb|ib|ic|rc|re|1overf|thermal|rs|rd|id|flicker)$", base):
            continue                                          # the device's sub-generators: the device total is used
        g = group_of(base)
        if g is None:
            unassigned[base] = float(np.sqrt(np.trapezoid(v ** 2, f)))
            continue
        groups[g] += v ** 2
    sub = {}
    for q in ("q.x1.q1", "q.x1.q2", "q.x1.q3", "q.x1.q4"):
        for gen in ("rb", "ib", "ic", "rc", "re"):
            key = f"onoise_{q}_{gen}"
            if key in cols:
                sub.setdefault(gen, np.zeros_like(f))
                sub[gen] += cols[key] ** 2
    return dict(f=f, total=total, groups={g: np.sqrt(v) for g, v in groups.items()},
                input_transistor_parts={k: np.sqrt(v) for k, v in sub.items()}, unassigned=unassigned)


def rms(f, s, fmax):
    m = f <= fmax
    return float(math.sqrt(np.trapezoid(s[m] ** 2, f[m])))


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    srcs = ["ideal", "50ohm"] if not args or args[0] == "both" else [args[0]]
    models.prepare()
    ng = H.NgSpice()
    out = {}
    for src in srcs:
        op = operating_point(ng, src)
        an = analytical(op, src)
        f_h, hmag = transfer(ng, src)
        sp = spice_noise(ng, src)
        f = sp["f"]
        h = np.interp(np.log10(f), np.log10(f_h), hmag)
        g0 = float(h[np.argmin(np.abs(f - 1e3))])
        rec = dict(op=op, gain_1kHz=g0, rinv=an["rinv"], gm_S=an["gm"], re_ohm=an["re"], groups={})
        print(f"\n== source: {src}; closed-loop gain at 1 kHz {g0:.3f}; G_m {an['gm']*1e3:.2f} mS")
        print(f"{'group':26s} {'analytical':>12s} {'ngspice':>12s} {'ratio':>7s} {'analytical':>12s} {'ngspice':>12s}")
        print(f"{'':26s} {'nV/rtHz in':>12s} {'at 100 kHz':>12s} {'':>7s} {'uV rms 10M':>12s} {'uV rms 10M':>12s}")
        tot_a = np.zeros_like(f)
        for g, _ in GROUPS:
            sa = an["groups"][g]
            out_a = np.sqrt(sa) * h
            if g == "output stage and RS":
                # R_S adds its own thermal noise at the output, in series with the load
                out_a = np.sqrt(sa * h ** 2 + 4 * K_B * T * RS_OUT)
            tot_a += out_a ** 2
            sg = sp["groups"][g]
            e_sp_in = float(np.interp(1e5, f, sg) / np.interp(1e5, f, h))
            ra, rsp = rms(f, out_a, 10e6), rms(f, sg, 10e6)
            rec["groups"][g] = dict(an_in_nV=math.sqrt(sa) * 1e9, spice_in_100kHz_nV=e_sp_in * 1e9,
                                    an_rms10M_uV=ra * 1e6, spice_rms10M_uV=rsp * 1e6,
                                    spice_density_out=sg.tolist())
            ratio = (math.sqrt(sa) / e_sp_in) if e_sp_in > 0 else float("nan")
            print(f"{g:26s} {math.sqrt(sa)*1e9:12.3f} {e_sp_in*1e9:12.3f} {ratio:7.3f} {ra*1e6:12.1f} {rsp*1e6:12.1f}")
        tot_a = np.sqrt(tot_a)
        e_tot_sp = float(np.interp(1e5, f, sp["total"]) / np.interp(1e5, f, h))
        e_tot_an = math.sqrt(sum(an["groups"].values()))
        print(f"{'total':26s} {e_tot_an*1e9:12.3f} {e_tot_sp*1e9:12.3f} {e_tot_an/e_tot_sp:7.3f} "
              f"{rms(f, tot_a, 10e6)*1e6:12.1f} {rms(f, sp['total'], 10e6)*1e6:12.1f}")
        print("  input transistors, ngspice at 100 kHz (nV/rtHz in): " + ", ".join(
            f"{k} {float(np.interp(1e5, f, v) / np.interp(1e5, f, h))*1e9:.3f}" for k, v in sp["input_transistor_parts"].items()))
        print("  input transistors, analytical (nV/rtHz in): " + ", ".join(
            f"{k} {math.sqrt(v)*1e9:.3f}" for k, v in an["parts"].items()))
        if sp["unassigned"]:
            print("  generators in no group (uV rms to 100 MHz):", {k: round(v * 1e6, 3) for k, v in sp["unassigned"].items()})
        # 1/f of the transistors' base currents, for the two slopes of the extrapolation
        s_white = sum(an["groups"].values())
        flick = {}
        for g in FLICKER_SLOPES:
            a = an["flicker"][g]
            with_f = np.sqrt(sp["total"] ** 2 + a / f * h ** 2)
            per_q = {}
            for qn, term in an["base"].items():
                per_q[qn] = term * S_IB_100HZ_1MA[TYPE[qn]] * (op[qn]["ic"] / 1e-3) ** g * 100.0 / (2 * Q_E * op[qn]["ib"])
            bands = {}
            for lo, hi in ((10.0, 1e3), (10.0, 1e5), (10.0, 1e7)):
                m = (f >= lo) & (f <= hi)
                bands[f"{lo:g}-{hi:g}"] = dict(white_uV=float(math.sqrt(np.trapezoid(sp["total"][m] ** 2, f[m]))) * 1e6,
                                               with_flicker_uV=float(math.sqrt(np.trapezoid(with_f[m] ** 2, f[m]))) * 1e6)
            flick[str(g)] = dict(a_V2=a, corner_Hz=a / s_white, at_100Hz_in_nV=math.sqrt(a / 100.0) * 1e9,
                                 per_transistor_corner_Hz={k: v / s_white for k, v in per_q.items()},
                                 bands=bands, spice_total_with_flicker=with_f.tolist())
            print(f"  1/f, slope {g}: input density at 100 Hz {math.sqrt(a/100)*1e9:.2f} nV/rtHz, corner {a/s_white/1e3:.2f} kHz; "
                  + "; ".join(f"{k}: {v['white_uV']:.2f} -> {v['with_flicker_uV']:.2f} uV" for k, v in bands.items()))
            print("     per transistor, corner (Hz): " + ", ".join(f"{k} {v/s_white:.0f}" for k, v in sorted(per_q.items(), key=lambda kv: -kv[1])))
        rx = resistor_excess(op, an)
        print(f"  resistor excess noise (front end at any output; RF and RG with the output at {V_OUT_DC:g} V DC):")
        print("     " + ", ".join(f"{k} {r['V']:.3f} V {r['P']*1e3:.1f} mW w {r['w']:.3g}" for k, r in rx["rows"].items()))
        for tech, t in rx["tech"].items():
            print(f"     {tech:28s} front-end corner {t['front_corner_Hz']:8.2f} Hz; feedback network {t['feedback_corner_Hz_at_VDC']:8.2f} Hz; "
                  + "own corners: " + ", ".join(f"{k} {p['corner_own_Hz']:.0f}" for k, p in t["per"].items()))
        rec.update(f=f.tolist(), h=h.tolist(), spice_total=sp["total"].tolist(), analytical_total=tot_a.tolist(),
                   spice_rms_uV={str(fm): rms(f, sp["total"], fm) * 1e6 for fm in (1e6, 10e6, 100e6)},
                   analytical_rms_uV={str(fm): rms(f, tot_a, fm) * 1e6 for fm in (1e6, 10e6, 100e6)},
                   analytical_in_nV={g: math.sqrt(v) * 1e9 for g, v in an["groups"].items()},
                   input_transistor_parts_nV={k: math.sqrt(v) * 1e9 for k, v in an["parts"].items()},
                   unassigned=sp["unassigned"], white_in_V2=s_white, flicker=flick, resistor_excess=rx)
        out[src] = rec
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "noise_budget.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    print("\nwritten", OUT / "noise_budget.json")


if __name__ == "__main__":
    main(sys.argv[1:])
