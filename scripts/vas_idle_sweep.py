"""How much VAS current design A needs on a board to win back its distortion at full power and 2 MHz.

Starts from pole_rearrangement_sim.py's 'scaled' front end on each board (R_E, R_C, R_EV and R_T
divided by k = C_node / 13.43 pF) and lowers R_T further, which raises the tail current and with it
the converter's current per side and the VAS's idle current (Eq. (19)).  For each R_T, RB1 is
re-tuned by bisection for 50 mA of output idle current; then:

  op     the tail and VAS currents;
  loop   phase margin and crossover without load and with 1 nF (the worst load of Table 36);
  step   the slew rate of the +-100 V step without load;
  sine   the full-power 2 MHz sine into 300 pF: amplitude, THD, H2, H3, H5 and the phase of H3
         against the fundamental, arg(X3) - 3 arg(X1) (near 0 deg: the VAS's sign; near 180 deg:
         the capacitance's), as in harmonic_phases.py.

The VAS cascodes and the input cascodes dissipate about (VAS idle current) x 114 V and (half the
tail current) x 114 V each at idle; both are printed.

Results go to ../sim/results/vas_idle_sweep.json, written after every point.

Usage: python vas_idle_sweep.py [board[:factor] ...]     (boards: 2L, 7628_cut; e.g. 2L:0.76 re-runs
       one point)
"""
import json
import sys
import time

import board_capacitance_sim as BS
import board_distortion_model as DMB
import hvamp_sim as H
import models
import pole_budget as PB
import pole_rearrangement_sim as PR
from ngspice_shared import NgSpice

OUT = H.RESULTS / "vas_idle_sweep.json"
RT_FACTORS = (1.0, 0.94, 0.88, 0.82, 0.76)


def main():
    picks = [a.split(":") for a in sys.argv[1:]] or [[b] for b in PR.BOARDS]
    caps = json.loads(BS.CAPS.read_text(encoding="utf-8"))
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for pick in picks:
        board = pick[0]
        base, c_node, k = PR.overrides(board, "scaled", caps)
        for fac in ([float(pick[1])] if len(pick) > 1 else RT_FACTORS):
            t0 = time.time()
            key = f"{board}_rt{fac:.2f}"
            over = dict(base, rt=round(base["rt"] * fac, 2))
            # RB1 falls by about 55 ohm per step of R_T; the bisection's range reaches down to 2.2 kohm
            over["rb1"] = str(PR.tune_rb1(ng, over, f"vsweep_{key}", lo=2200.0, hi=2900.0))
            op = PR.op_point(ng, over, f"vsweep_{key}")
            tag = f"_vsweep_{key}"
            rec = dict(board=board, k=k, C_node_pF=c_node, rt_factor=fac,
                       over={a: b for a, b in over.items() if a != "cboard"}, op=op,
                       p_vas_cascode_W=op["i_q9_A"] * 114.0, p_input_cascode_W=op["i_tail_n_A"] / 2 * 114.0)
            rec["loop"] = {}
            for cl in (0.0, 1e-9):
                o, _ = PB.run_case(ng, f"vsweep_{key}", "vfa", over, cl)
                rec["loop"][f"{cl*1e12:g}pF"] = dict(f_c_MHz=o["f_c_MHz"], pm_deg=o["pm_deg"])
            st = H.check_step(ng, "vfa", BS.DEV, over=over, tag=tag, rs=BS.RS, cls=(0,))
            rec["slew_V_per_us"] = [st["0pF"]["rise"]["slew_V_per_us"], st["0pF"]["fall"]["slew_V_per_us"]]
            sn = H.check_sine(ng, "vfa", BS.DEV, over=over, tag=tag, rs=BS.RS, cls=(300e-12,), f0=2e6)
            x, ph3 = DMB.harmonics(H.RUNS / "sine" / f"vfa{tag}_{BS.DEV}" / "cl300p_2MHz" / "sine.txt", 1)
            a1 = abs(x[0])
            rec["sine"] = dict(amp_V=a1, thd_pct=sn["300pF"]["thd_pct"], h2_pct=abs(x[1]) / a1 * 100,
                               h3_pct=abs(x[2]) / a1 * 100, h5_pct=abs(x[4]) / a1 * 100, h3_phase_deg=ph3,
                               settled=sn["300pF"]["settled"])
            rec["seconds"] = time.time() - t0
            res[key] = rec
            OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
            print(f"{key}: R_T {over['rt']} ohm, RB1 {over['rb1']}, tail {op['i_tail_n_A']*1e3:.1f} mA, VAS idle "
                  f"{op['i_q9_A']*1e3:.2f} mA, PM {rec['loop']['0pF']['pm_deg']:.1f}/{rec['loop']['1000pF']['pm_deg']:.1f} deg, "
                  f"f_c {rec['loop']['0pF']['f_c_MHz']:.2f} MHz, slew {rec['slew_V_per_us'][0]:.0f}/{rec['slew_V_per_us'][1]:.0f} V/us, "
                  f"THD {rec['sine']['thd_pct']:.3f} % (H2 {rec['sine']['h2_pct']:.2f}, H3 {rec['sine']['h3_pct']:.2f} "
                  f"at {ph3:.0f} deg, H5 {rec['sine']['h5_pct']:.2f}), {rec['seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
