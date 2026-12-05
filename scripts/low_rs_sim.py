"""Design A with a 10 ohm series resistor instead of 47 ohm (Section 2.1), simulated.

A 10 ohm R_S would give design A benchmark 2's small-signal bandwidth into large loads (Section 2.1), but the pole plan
of Section 3.5 (benchmark2_comparison.py) expects it to cost about 15 deg of phase margin with 10 nF, because each output
transistor then reflects up to 263 pF instead of 56 pF onto the drivers.  The same pole plan expects a node capacitance
raised 1.40 times to restore Table E's margin.  The cases:

  rs47      design A as in Table 5: R_S = 47 ohm, CC1 = CC2 = 3 pF (the reference, run with the same settings)
  rs10      R_S = 10 ohm, CC1 = CC2 = 3 pF
  rs10_cc   R_S = 10 ohm, CC1 = CC2 = 5.6 pF (the nearest E12 value: node capacitance 13.43 -> 18.63 pF, 1.39 times)

For each case:
  loop   the loop gain and its blocks (pole_budget.run_case, with pole_budget.RS set to the case's R_S): crossover,
         phase margin, gain margin, the output stage's lag at the crossover and |T(2 MHz)|, for loads of 0, 300 pF,
         1 nF, 10 nF, 100 nF and 1 uF;
  ac     the closed-loop response at the load, swept from 10 Hz so that the reference gain is the DC gain even with
         1 uF: -3 dB frequency and peaking, for 0, 1 nF, 10 nF, 100 nF and 1 uF;
  small  a +-1 V step at the load (hvamp_sim.check_step with 25 mV at the input): overshoot and 1 % settling, for 0,
         300 pF, 1 nF and 10 nF;
  step   the +-100 V step (hvamp_sim.check_step): slew rate, overshoot and settling, without load and with 300 pF;
  sine   the full-power 2 MHz sine (hvamp_sim.check_sine): amplitude and THD, without load and with 300 pF.

Results go to ../sim/results/low_rs_sim.json, written after every case.  A case takes a few minutes.

Usage: python low_rs_sim.py [case-key ...]
       python low_rs_sim.py reread      (recomputes the -3 dB frequencies from the saved sweeps, no simulation)
"""
import json
import math
import sys
import time

import numpy as np

import hvamp_sim as H
import models
import pole_budget as PB
from ngspice_shared import NgSpice

OUT = H.RESULTS / "low_rs_sim.json"
DEV = "mje15034"
CASES = [
    ("rs47", "design A, R_S = 47 ohm, CC1 = CC2 = 3 pF", 47.0, 3.0),
    ("rs10", "R_S = 10 ohm, CC1 = CC2 = 3 pF", 10.0, 3.0),
    ("rs10_cc", "R_S = 10 ohm, CC1 = CC2 = 5.6 pF", 10.0, 5.6),
]
LOOP_LOADS = (0, 300e-12, 1e-9, 10e-9, 100e-9, 1e-6)
AC_LOADS = (0, 1e-9, 10e-9, 100e-9, 1e-6)
SMALL_LOADS = (0, 300e-12, 1e-9, 10e-9)
BIG_LOADS = (0, 300e-12)


def loop_extras(curves: dict) -> dict:
    """|T| at 2 MHz and the gain margin, from pole_budget's curves."""
    f = np.array(curves["f"])
    mag = np.array(curves["mag_t"])
    ph = np.array(curves["ph_t"])
    t2 = float(10 ** np.interp(math.log10(2e6), np.log10(f), np.log10(mag)))
    i180 = np.nonzero(ph <= -180)[0]
    gm = float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf")
    return dict(t_2MHz=t2, gm_dB=gm)


def f3_interp(f, g):
    """-3 dB frequency, interpolated in log-log between the two sweep points around the crossing (the first point
    past the crossing alone would read up to one step, 4.7 % at 50 points per decade, high)."""
    g0 = g[0]
    i3 = np.nonzero(g < g0 / math.sqrt(2))[0]
    if not i3.size:
        return float("nan")
    k = int(i3[0])
    x0, x1 = math.log10(f[k - 1]), math.log10(f[k])
    y0, y1, yt = math.log10(g[k - 1]), math.log10(g[k]), math.log10(g0 / math.sqrt(2))
    return float(10 ** (x0 + (yt - y0) * (x1 - x0) / (y1 - y0)))


def ac_case(ng, key, over, rs, cl):
    """Closed-loop response at the load from 10 Hz to 200 MHz."""
    folder = H.RUNS / "ac" / f"vfa_lowrs_{key}_{DEV}" / f"cl{cl*1e12:g}p"
    body = H.bench("vfa", DEV, "VIN in 0 DC 0 AC 1\n", rs, cl, over) + H.op_nodeset(ng, "vfa", DEV, over, rs)
    errs = H.run(ng, H.write(folder, H.deck("ac vfa", DEV, body, "ac dec 50 10 200meg\nwrdata ac.txt v(out) v(outi)"),
                             "ac.cir"))
    return ac_read(key, rs, cl, errs)


def ac_read(key, rs, cl, errs=None):
    """Reads a saved closed-loop response (also used by 'reread', which needs no simulation)."""
    folder = H.RUNS / "ac" / f"vfa_lowrs_{key}_{DEV}" / f"cl{cl*1e12:g}p"
    d = H.cols(folder / "ac.txt")
    f = d[:, 0]
    g = np.abs(d[:, 1] + 1j * d[:, 2])
    g0 = g[0]
    f3 = f3_interp(f, g)
    out = dict(gain_dc=float(g0), f3_Hz=f3, peak_dB=float(20 * math.log10(g.max() / g0)),
               f_rc_Hz=float(1 / (2 * math.pi * rs * cl)) if cl else None, errors=errs or [])
    print(f"ac {key} CL={cl*1e12:g} pF: gain {g0:.3f}, f3 {f3/1e3:.1f} kHz, peak {out['peak_dB']:.2f} dB"
          + (f", R_S C_L corner {out['f_rc_Hz']/1e3:.1f} kHz" if cl else ""), errs or "", flush=True)
    return out


def run_case(ng, key, label, rs, cc):
    over = dict(PB.A, cc=f"{cc:g}p")
    rec = dict(label=label, rs_ohm=rs, cc_pF=cc)
    tag = f"_lowrs_{key}"
    rec["op"] = H.check_op(ng, "vfa", DEV, over=over, tag=tag)
    PB.RS = rs
    rec["loop"] = {}
    for cl in LOOP_LOADS:
        o, c = PB.run_case(ng, f"lowrs_{key}", "vfa", over, cl)
        o.update(loop_extras(c))
        rec["loop"][f"{cl*1e12:g}pF"] = o
        print(f"loop {key} {cl*1e12:g} pF: crossover {o['f_c_MHz']:.2f} MHz, PM {o['pm_deg']:.1f} deg, "
              f"GM {o['gm_dB']:.1f} dB, output-stage lag {o['lag_os']:.1f} deg, |T(2 MHz)| {o['t_2MHz']:.2f}",
              flush=True)
    PB.RS = 47.0
    rec["ac"] = {f"{cl*1e12:g}pF": ac_case(ng, key, over, rs, cl) for cl in AC_LOADS}
    rec["small_step"] = H.check_step(ng, "vfa", DEV, over=over, tag=tag + "_small", rs=rs, cls=SMALL_LOADS, amp=0.025)
    rec["step"] = H.check_step(ng, "vfa", DEV, over=over, tag=tag, rs=rs, cls=BIG_LOADS)
    rec["sine2M"] = H.check_sine(ng, "vfa", DEV, over=over, tag=tag, rs=rs, cls=BIG_LOADS, f0=2e6)
    return rec


def summary(res: dict) -> None:
    for key, r in res.items():
        lp, ac = r["loop"], r["ac"]
        print(f"{key:8s} PM " + "/".join(f"{lp[k]['pm_deg']:.1f}" for k in lp) + " deg; f3 "
              + "/".join(f"{ac[k]['f3_Hz']/1e3:.4g}" for k in ac) + " kHz; peak "
              + "/".join(f"{ac[k]['peak_dB']:.2f}" for k in ac) + " dB; small-step overshoot "
              + "/".join(f"{r['small_step'][k]['rise']['overshoot_pct']:.1f}" for k in r["small_step"])
              + f" %; slew {r['step']['0pF']['rise']['slew_V_per_us']:.0f}/{r['step']['0pF']['fall']['slew_V_per_us']:.0f}"
              f" V/us; THD 2 MHz {r['sine2M']['0pF']['thd_pct']:.3f}/{r['sine2M']['300pF']['thd_pct']:.3f} %",
              flush=True)


def main():
    keys = sys.argv[1:]
    if keys[:1] == ["reread"]:
        # recompute the -3 dB frequencies from the saved sweeps, without simulating
        res = json.loads(OUT.read_text(encoding="utf-8"))
        for key, _, rs, _ in CASES:
            if key in res:
                res[key]["ac"] = {f"{cl*1e12:g}pF": ac_read(key, rs, cl, res[key]["ac"][f"{cl*1e12:g}pF"]["errors"])
                                  for cl in AC_LOADS}
        OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
        summary({k: res[k] for k, *_ in CASES if k in res})
        return
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for key, label, rs, cc in CASES:
        if keys and key not in keys:
            continue
        t0 = time.time()
        print(f"\n=== {key}: {label}", flush=True)
        rec = run_case(ng, key, label, rs, cc)
        rec["seconds"] = time.time() - t0
        res[key] = rec
        OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
        print(f"=== {key} done in {rec['seconds']:.0f} s", flush=True)
    summary({k: res[k] for k, *_ in CASES if k in res})


if __name__ == "__main__":
    main()
