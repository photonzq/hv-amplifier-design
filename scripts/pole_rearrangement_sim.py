"""Can design A win back on a board what the board's node capacitance costs it?  Two adjustments,
simulated with the boards' capacitance of board_capacitance_sim.py (CC1 = CC2 = 0):

  gm      the input pairs' emitter resistors R_E lowered so that the front end's transconductance
          G_m (Eqs. (20)-(21)) grows in proportion to C_node: (r_e + R_E) = (r_e + 100 ohm) / k with
          r_e = 2.76 ohm and k = C_node / 13.43 pF (Eq. (88)).  The crossover of Eq. (22) returns to
          the design's, and since f_os of Eq. (36) grows with C_node, so does the margin.  The
          currents of Eqs. (18)-(19), and with them the slew current, are unchanged.
  scaled  the whole front end impedance-scaled by k: R_E, R_C, R_EV and R_T divided by k, so that the
          tail current, the VAS currents (idle and largest) and G_m grow by k.  RB1 is re-tuned by
          bisection for 50 mA of output idle current, because QB carries more of the VAS's idle
          current.  Slew rate, crossover and the VAS's drive per side return to the design's.
  ree     G_m raised as in 'gm', but with R_E kept at 100 ohm and a resistor R_t from emitter to emitter
          of each input pair, the trimmer of a prototype: 1/R_t = 1/R_diff - 1/(2 R_E) with
          R_diff = 2 (r_e + R_E) / k - 2 r_e, the degeneration that 'gm' sets; it carries no DC.
  trim    'scaled' with R_T lowered by a further 6 %, the step of vas_idle_sweep.py at which the
          distortion at 2 MHz is lowest: the tail current rises by about 6 % and the VAS's idle
          current, the difference of two similar voltages over R_EV (Eq. (19)), by about a quarter.

Boards: the two-layer board ('2L', C_node = 16.80 pF) and the 7628 board with the node's planes cut
out ('7628_cut', 19.98 pF); 'design_gm' re-runs nothing and is only the design's reference (taken from
board_capacitance_sim.json).  Each case runs board_capacitance_sim.run_case (loop at 0 pF, 300 pF,
1 nF and 10 nF; closed-loop AC; +-100 V step; full-power 2 MHz sine), plus an operating point that
prints the tail and VAS currents.

Results go to ../sim/results/pole_rearrangement_sim.json and pole_rearrangement_curves.json, written
after every case.  A case takes about half a minute, plus about a minute for the RB1 bisection.

Usage: python pole_rearrangement_sim.py [case-key ...]
"""
import json
import re
import sys
import time

import board_capacitance_sim as BS
import hvamp_sim as H
import models
import pole_budget as PB
from ngspice_shared import NgSpice

OUT = H.RESULTS / "pole_rearrangement_sim.json"
OUT_CURVES = H.RESULTS / "pole_rearrangement_curves.json"
R_E0, R_E_RE = 100.0, 2.76          # ohm: design A's R_E and the input transistors' r_e at 9.37 mA
C_NODE_0 = 13.43                    # pF
BOARDS = {"2L": ("two-layer", "capacitance"), "7628_cut": ("JLC04161H-7628", "capacitance_void")}
CASES = [(f"{b}_{v}", b, v) for b in BOARDS for v in ("gm", "scaled", "trim", "ree")]
RT_TRIM = 0.94
OP_NAMES = ["(v(x1.o1)-v(outi))/1", "@q.x1.q9[ic]", "@q.x1.q10[ic]", "@q.x1.qtn[ic]", "@q.x1.qtp[ic]",
            "@q.x1.qb[ic]", "v(x1.d1)", "v(x1.d2)"]


def op_point(ng, over, tag):
    body = H.bench("vfa", BS.DEV, "VIN in 0 DC 0\n", BS.RS, 0, over)
    folder = H.RUNS / "pole_rearrangement" / f"op_{tag}"
    H.run(ng, H.write(folder, H.deck("op", BS.DEV, body, "op\nprint " + " ".join(OP_NAMES) + "\n"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    return dict(iq_out_A=val(OP_NAMES[0]), i_q9_A=abs(val(OP_NAMES[1])), i_q10_A=abs(val(OP_NAMES[2])),
                i_tail_n_A=abs(val(OP_NAMES[3])), i_tail_p_A=abs(val(OP_NAMES[4])), i_qb_A=abs(val(OP_NAMES[5])),
                v_link_V=val("v(x1.d1)") - val("v(x1.d2)"))


def tune_rb1(ng, over, tag, lo=2500.0, hi=2900.0):
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if op_point(ng, dict(over, rb1=f"{mid:.1f}"), tag)["iq_out_A"] < 0.050:
            lo = mid
        else:
            hi = mid
    return round(0.5 * (lo + hi))


def overrides(board, variant, caps):
    cb = BS.cboard(caps[BOARDS[board][0]][BOARDS[board][1]])
    c_node = BS.C_MU_NODE + cb["bp"] + cb["bn"]
    k = c_node / C_NODE_0
    over = dict(PB.A, cc="0p", cboard=cb)
    if variant == "gm":
        over["re"] = round((R_E0 + R_E_RE) / k - R_E_RE, 2)
    elif variant == "ree":
        r_diff = 2 * (R_E0 + R_E_RE) / k - 2 * R_E_RE
        over["ree"] = round(1 / (1 / r_diff - 1 / (2 * R_E0)), 1)
    else:
        over.update(re=round(R_E0 / k, 2), rc=round(100.0 / k, 2), rev=round(33.0 / k, 2), rt=round(66.5 / k, 2))
        if variant == "trim":
            over["rt"] = round(over["rt"] * RT_TRIM, 2)
    return over, c_node, k


def main():
    keys = sys.argv[1:]
    caps = json.loads(BS.CAPS.read_text(encoding="utf-8"))
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    curves = json.loads(OUT_CURVES.read_text(encoding="utf-8")) if OUT_CURVES.exists() else {}
    for key, board, variant in CASES:
        if keys and key not in keys:
            continue
        t0 = time.time()
        over, c_node, k = overrides(board, variant, caps)
        if variant in ("scaled", "trim"):
            over["rb1"] = str(tune_rb1(ng, over, f"tune_{key}", lo=2200.0))
        print(f"\n=== {key}: C_node {c_node:.2f} pF, k = {k:.3f}, R_E {over['re']} ohm, R_C {over['rc']} ohm, "
              f"R_EV {over.get('rev', 33)} ohm, R_T {over['rt']} ohm, RB1 {over['rb1']}", flush=True)
        op = op_point(ng, over, key)
        print("op: " + ", ".join(f"{a} {b*1e3:.2f} m" for a, b in op.items()), flush=True)
        # run_case takes CC from its argument and the board from 'src'; pass the overrides through
        saved_a = PB.A
        try:
            PB.A = {kk: vv for kk, vv in over.items() if kk not in ("cc", "cboard")}
            rec, cur = BS.run_case(ng, f"rearr_{key}", f"{key}", BOARDS[board], 0.0, caps)
        finally:
            PB.A = saved_a
        rec.update(board=board, variant=variant, k=k, C_node_pF=c_node, over={a: b for a, b in over.items() if a != "cboard"},
                   op_detail=op, seconds=time.time() - t0)
        res[key] = rec
        curves[key] = cur
        OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
        OUT_CURVES.write_text(json.dumps(curves), encoding="utf-8", newline="\n")
        print(f"=== {key} done in {rec['seconds']:.0f} s", flush=True)
    BS.summary(res)


if __name__ == "__main__":
    main()
