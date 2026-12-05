"""One table of design A on the boards with its front end adjusted, from
sim/results/board_capacitance_sim.json and pole_rearrangement_sim.json (no simulation is run):
for each case the front end's values, the tail and VAS idle currents, the total idle power, the slew
rate without load, the crossover and phase margin over the four loads, the closed loop's -3 dB
frequency without load and with 300 pF, the 1 % settling into 300 pF, and the THD of the full-power
2 MHz sine without load and into 300 pF with its third harmonic and that harmonic's phase.

Usage: python compensation_table.py
"""
import json
import sys

import board_distortion_model as DMB
import hvamp_sim as H

ORDER = [("design", "bs"), ("2L", "bs"), ("2L_gm", "pr"), ("2L_scaled", "pr"), ("2L_trim", "pr"),
         ("7628_cut", "bs"), ("7628_cut_gm", "pr"), ("7628_cut_scaled", "pr"), ("7628_cut_trim", "pr")]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    bs = json.loads((H.RESULTS / "board_capacitance_sim.json").read_text(encoding="utf-8"))
    pr = json.loads((H.RESULTS / "pole_rearrangement_sim.json").read_text(encoding="utf-8"))
    rows = {}
    for key, src in ORDER:
        r = (bs if src == "bs" else pr).get(key)
        if r is None:
            continue
        lp, st, ac, sn = r["loop"], r["step"], r["ac"], r["sine2M"]
        over = r.get("over", {})
        tag = f"vfa_board_{key}" if src == "bs" else f"vfa_board_rearr_{key}"
        x, ph3 = DMB.harmonics(H.RUNS / "sine" / f"{tag}_mje15034" / "cl300p_2MHz" / "sine.txt", 1)
        op = r.get("op_detail", {})
        rows[key] = dict(
            re=over.get("re", 100), rc=over.get("rc", 100), rev=over.get("rev", 33), rt=over.get("rt", 66.5),
            rb1=over.get("rb1", "2742"), tail_mA=op.get("i_tail_n_A", 0.019) * 1e3,
            vas_idle_mA=op.get("i_q9_A", 0.00696) * 1e3, p_idle_W=r["op"]["p_total_W"],
            slew=(st["0pF"]["rise"]["slew_V_per_us"], st["0pF"]["fall"]["slew_V_per_us"]),
            f_c=[lp[k]["f_c_MHz"] for k in lp], pm=[lp[k]["pm_deg"] for k in lp], gm=[lp[k]["gm_dB"] for k in lp],
            t2=lp["0pF"]["t_2MHz"], f3=(ac["0pF"]["f3_Hz"] / 1e6, ac["300pF"]["f3_Hz"] / 1e6),
            settle_300=(st["300pF"]["rise"]["settle_1pct_ns"], st["300pF"]["fall"]["settle_1pct_ns"]),
            overshoot_300=max(st["300pF"]["rise"]["overshoot_pct"], st["300pF"]["fall"]["overshoot_pct"]),
            thd=(sn["0pF"]["thd_pct"], sn["300pF"]["thd_pct"]), amp_300=sn["300pF"]["amp_out_V"],
            h3=abs(x[2]) / abs(x[0]) * 100, h3_phase=ph3)
    for key, w in rows.items():
        print(f"{key:16s} R_E/R_C/R_EV/R_T {w['re']}/{w['rc']}/{w['rev']}/{w['rt']} RB1 {w['rb1']}; tail {w['tail_mA']:.1f} mA, "
              f"VAS {w['vas_idle_mA']:.2f} mA, P {w['p_idle_W']:.1f} W; slew {w['slew'][0]:.0f}/{w['slew'][1]:.0f}; "
              f"f_c {'/'.join(f'{v:.2f}' for v in w['f_c'])}; PM {'/'.join(f'{v:.1f}' for v in w['pm'])}; "
              f"GM {min(w['gm']):.1f}-{max(w['gm']):.1f} dB; |T(2M)| {w['t2']:.2f}; f3 {w['f3'][0]:.2f}/{w['f3'][1]:.2f}; "
              f"settle {w['settle_300'][0]:.0f}/{w['settle_300'][1]:.0f} ns, overshoot {w['overshoot_300']:.2f} %; "
              f"THD {w['thd'][0]:.2f}/{w['thd'][1]:.2f} % ({w['amp_300']:.1f} V), H3 {w['h3']:.2f} % at {w['h3_phase']:.0f} deg")
    (H.RESULTS / "compensation_table.json").write_text(json.dumps(rows, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
