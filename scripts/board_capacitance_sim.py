"""Design A simulated with the boards' capacitance to ground (Section 5.17).

The closed-form capacitance of each net's copper to ground (Eq. (87); inductance_breakdown.py four,
sim/results/inductance_breakdown_4layer.json) is added to design A's netlist through hvamp_sim's
'cboard' option, as capacitors to ground at these nodes:

  bp    C(bp) + C(b13): the node's copper and the driver's base pin behind its stopper RX13
  bn    C(bn) + C(b14), with b14 taken equal to b13 (the halves are copies)
  d1    C(d1) + C(b15): the driver's emitter and the output transistor's base pin behind RX15
  d2    C(d2) + C(b16), with b16 taken equal to b15
  o1    C(e15), o2 C(e16): the output emitters before R_O
  outi  C(outi)

The stoppers RX13-RX16 are not in the netlist.  Behind tens of ohms, a picofarad's pole lies at
gigahertz, far above the loop's crossover, so each pin's capacitance is lumped onto its node.

Cases: the design without board (CC1 = CC2 = 3 pF); the two-layer board with CC1 and CC2 kept and
removed; the 7628 board with the planes beneath the node, and with them cut out (CC1 = CC2 = 0, and
the cut-out also with 3 pF kept); the 2116, 3313 and 1080 boards with the cut-out (CC1 = CC2 = 0).

For each case, with R_S = 47 ohm:
  loop   the loop gain and its blocks (pole_budget.run_case): crossover, phase margin, gain margin,
         the output stage's lag at the crossover and |T(2 MHz)|, without load and with 300 pF,
         1 nF and 10 nF;
  ac     the closed-loop response (hvamp_sim.check_ac): -3 dB frequency and peaking, without load
         and with 300 pF and 1 nF;
  step   the +-100 V step (hvamp_sim.check_step): slew rate, overshoot and settling, without load
         and with 300 pF and 1 nF;
  sine   the full-power 2 MHz sine (hvamp_sim.check_sine): amplitude and THD, without load and
         with 300 pF.
Next to each case, the closed form of Table 35 scaled with 1/C_node (Eq. (88), now with the driver's
base pins b13 and b14): slew rate, |T(2 MHz)| and crossover.

Results go to ../sim/results/board_capacitance_sim.json (summary) and
../sim/results/board_capacitance_curves.json (loop-gain curves), written after every case.
A case takes about a minute.

Usage: python board_capacitance_sim.py [case-key ...]
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

import hvamp_sim as H
import models
import pole_budget as PB
from ngspice_shared import NgSpice

ROOT = Path(__file__).resolve().parent.parent
CAPS = ROOT / "sim" / "results" / "inductance_breakdown_4layer.json"
OUT = H.RESULTS / "board_capacitance_sim.json"
OUT_CURVES = H.RESULTS / "board_capacitance_curves.json"
DEV = "mje15034"
RS = 47.0

# Table F's analytical design point (Section 3.5): C_node = 13.43 pF with CC1 = CC2 = 3 pF, of which
# 7.43 pF are the collector-base capacitances of Q11-Q14
C_MU_NODE, C_NODE_0, SLEW_0, T2_0, FC_0 = 7.43, 13.43, 2278.0, 3.9, 7.59

CASES = [
    ("design", "design, no board, CC1 = CC2 = 3 pF", None, 3.0),
    ("2L_cc3", "two-layer board, CC1 = CC2 = 3 pF", ("two-layer", "capacitance"), 3.0),
    ("2L", "two-layer board, CC1 = CC2 = 0", ("two-layer", "capacitance"), 0.0),
    ("7628", "7628, planes beneath the node, CC1 = CC2 = 0", ("JLC04161H-7628", "capacitance"), 0.0),
    ("7628_cut", "7628, node cut out, CC1 = CC2 = 0", ("JLC04161H-7628", "capacitance_void"), 0.0),
    ("7628_cut_cc3", "7628, node cut out, CC1 = CC2 = 3 pF", ("JLC04161H-7628", "capacitance_void"), 3.0),
    ("2116_cut", "2116, node cut out, CC1 = CC2 = 0", ("JLC04161H-2116", "capacitance_void"), 0.0),
    ("3313_cut", "3313, node cut out, CC1 = CC2 = 0", ("JLC04161H-3313", "capacitance_void"), 0.0),
    ("1080_cut", "1080, node cut out, CC1 = CC2 = 0", ("JLC04161H-1080", "capacitance_void"), 0.0),
]
LOADS = (0, 300e-12, 1e-9, 10e-9)


def cboard(cap: dict) -> dict:
    """The capacitors added to the netlist (pF), from one board's closed-form net capacitances."""
    c = {k: v["total"] for k, v in cap.items()}
    return dict(bp=c["bp"] + c["b13"], bn=c["bn"] + c["b13"], d1=c["d1"] + c["b15"], d2=c["d2"] + c["b15"],
                o1=c["e15"], o2=c["e16"], outi=c["outi"])


def loop_extras(curves: dict) -> dict:
    """|T| at 2 MHz and the gain margin, from pole_budget's curves."""
    f = np.array(curves["f"])
    mag = np.array(curves["mag_t"])
    ph = np.array(curves["ph_t"])
    t2 = float(10 ** np.interp(math.log10(2e6), np.log10(f), np.log10(mag)))
    i180 = np.nonzero(ph <= -180)[0]
    gm = float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf")
    f180 = float(f[i180[0]]) if i180.size else float("nan")
    return dict(t_2MHz=t2, gm_dB=gm, f_180_MHz=f180 / 1e6)


def run_case(ng, key, label, src, cc, caps):
    over = dict(PB.A, cc=f"{cc:g}p")
    rec = dict(label=label, cc_pF=cc)
    cb = {}
    if src:
        cb = cboard(caps[src[0]][src[1]])
        over["cboard"] = cb
    rec["cboard_pF"] = cb
    c_node = C_MU_NODE + 2 * cc + cb.get("bp", 0.0) + cb.get("bn", 0.0)
    rec["closed_form"] = dict(C_node_pF=c_node, slew_V_per_us=SLEW_0 * C_NODE_0 / c_node,
                              t_2MHz=T2_0 * C_NODE_0 / c_node, f_c_MHz=FC_0 * C_NODE_0 / c_node)
    tag = f"_board_{key}"
    rec["op"] = H.check_op(ng, "vfa", DEV, over=over, tag=tag)
    rec["loop"], curves = {}, {}
    for cl in LOADS:
        o, c = PB.run_case(ng, f"board_{key}", "vfa", over, cl)
        o.update(loop_extras(c))
        rec["loop"][f"{cl*1e12:g}pF"] = o
        curves[f"{cl*1e12:g}pF"] = dict(f=c["f"], mag_t=c["mag_t"], ph_t=c["ph_t"], lag_os=c["lag_os"])
        print(f"loop {key} {cl*1e12:g} pF: crossover {o['f_c_MHz']:.2f} MHz, PM {o['pm_deg']:.1f} deg, "
              f"GM {o['gm_dB']:.1f} dB, output-stage lag {o['lag_os']:.1f} deg, |T(2 MHz)| {o['t_2MHz']:.2f}",
              flush=True)
    rec["ac"] = H.check_ac(ng, "vfa", DEV, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9))
    rec["step"] = H.check_step(ng, "vfa", DEV, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9))
    rec["sine2M"] = H.check_sine(ng, "vfa", DEV, over=over, tag=tag, rs=RS, cls=(0, 300e-12), f0=2e6)
    return rec, curves


def summary(res: dict) -> None:
    print("\ncase           C_node   slew cf/sim (rise/fall)   |T(2M)| cf/sim   f_c 0 pF   PM 0/300p/1n/10n      "
          "lag_os 0/10n   f3 0 pF   THD 2 MHz 0/300 pF")
    for key, r in res.items():
        cf, lp, st, ac, sn = r["closed_form"], r["loop"], r["step"]["0pF"], r["ac"]["0pF"], r["sine2M"]
        print(f"{key:13s} {cf['C_node_pF']:6.2f}   {cf['slew_V_per_us']:5.0f} / {st['rise']['slew_V_per_us']:5.0f}/"
              f"{st['fall']['slew_V_per_us']:5.0f}      {cf['t_2MHz']:4.2f} / {lp['0pF']['t_2MHz']:4.2f}      "
              f"{lp['0pF']['f_c_MHz']:5.2f}    " + "/".join(f"{lp[k]['pm_deg']:.1f}" for k in lp)
              + f"   {lp['0pF']['lag_os']:4.1f}/{lp['10000pF']['lag_os']:4.1f}   {ac['f3_Hz']/1e6:5.2f}    "
              f"{sn['0pF']['thd_pct']:.3f}/{sn['300pF']['thd_pct']:.3f} %", flush=True)


def main():
    keys = sys.argv[1:]
    caps = json.loads(CAPS.read_text(encoding="utf-8"))
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    curves = json.loads(OUT_CURVES.read_text(encoding="utf-8")) if OUT_CURVES.exists() else {}
    for key, label, src, cc in CASES:
        if keys and key not in keys:
            continue
        t0 = time.time()
        print(f"\n=== {key}: {label}", flush=True)
        rec, cur = run_case(ng, key, label, src, cc, caps)
        rec["seconds"] = time.time() - t0
        res[key] = rec
        curves[key] = cur
        OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
        OUT_CURVES.write_text(json.dumps(curves), encoding="utf-8", newline="\n")
        print(f"=== {key} done in {rec['seconds']:.0f} s", flush=True)
    order = [k for k, *_ in CASES if k in res]
    summary({k: res[k] for k in order})


if __name__ == "__main__":
    main()
