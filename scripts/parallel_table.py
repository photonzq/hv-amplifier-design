"""Print the four-module results (from parallel_sim.py's JSON files) as the numbers quoted in
the note, so that nothing is transcribed by hand.  Usage: python parallel_table.py <case> ..."""
import glob
import json
import sys
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "sim" / "results"


CHECKS = {"op", "loop", "ac", "step", "sine", "noise"}


def load(case):
    """Merge this case's result files; the remainder of each file name must consist of check
    names only, so that case 'A1x4' does not pick up the files of 'A1x4_mis'."""
    out = {}
    prefix = f"parallel_{case}_"
    for f in sorted(glob.glob(str(RES / f"{prefix}*.json"))):
        rest = Path(f).stem[len(prefix):].split("_")
        if rest and set(rest) <= CHECKS:
            out.update(json.load(open(f, encoding="utf-8")))
    return out


for case in sys.argv[1:]:
    d = load(case)
    print(f"== {case}")
    if "op" in d:
        o = d["op"]
        print(f"  idle: offset {o['v_out']*1e3:.1f} mV, DC module currents {[round(x, 2) for x in o['i_circ_mA']]} mA, "
              f"output idle {[round(x, 1) for x in o['i_q_out_mA']]} mA, power {o['p_total_W']:.1f} W")
    if "loop" in d:
        for cl, v in d["loop"].items():
            print(f"  loop {cl}: crossover {v['f_cross_Hz']/1e6:.2f} MHz, PM {v['pm_deg']:.1f} deg, GM {v['gm_dB']:.1f} dB")
    if "ac" in d:
        for cl, v in d["ac"].items():
            print(f"  ac {cl}: f3 {v['f3_Hz']/1e6:.2f} MHz, peak {v['peak_dB']:.2f} dB, at 2 MHz {v['at2MHz_dB']:+.2f} dB")
    if "step" in d:
        for cl, v in d["step"].items():
            r, fl = v["rise"], v["fall"]
            print(f"  step {cl}: 10-90 {r['t_10_90_ns']:.0f}/{fl['t_10_90_ns']:.0f} ns, slew {r['slew_V_per_us']:.0f}/"
                  f"{fl['slew_V_per_us']:.0f} V/us, overshoot {r['overshoot_pct']:.1f}/{fl['overshoot_pct']:.1f} %, settle "
                  f"{r['settle_ns']:.0f}/{fl['settle_ns']:.0f} ns, module peaks {[round(x, 2) for x in r['i_peak_per_module_A']]} A")
    for key in ("sine2M", "sine1M"):
        if key in d:
            s = d[key]
            amps = [m["i_amp_A"] for m in s["modules"]]
            ph = [m["i_phase_deg"] for m in s["modules"]]
            print(f"  {key}: amplitude {s['amp_out_V']:.1f} V, THD {s['thd_pct']:.3f} %, supply {s['p_supply_W']:.1f} W; "
                  f"module current amplitudes {[round(x, 3) for x in amps]} A (spread {100*(max(amps)-min(amps))/(sum(amps)/len(amps)):.1f} %), "
                  f"phases {[round(x, 1) for x in ph]} deg")
            for k, m in enumerate(s["modules"], 1):
                print(f"     module {k}: output NPN/PNP {m['p_npn_W']:.1f}/{m['p_pnp_W']:.1f} W, worst NPN {m['peak_npn_W']:.1f} W at "
                      f"{m['peak_npn_vce_V']:.0f} V and {m['peak_npn_ic_A']:.3f} A")
    if "noise" in d:
        print(f"  noise: {d['noise']['vrms_to_10MHz']*1e3:.3f} mV rms to 10 MHz")
