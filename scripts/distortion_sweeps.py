"""Distortion against frequency and amplitude (Section 5.12 of the note): designs A and B as in
Table 5 and design C2 as in Table 13, without load and with 300 pF behind 47 ohm.

  freq    the full +-100 V input range (2.5 V at the input) at 0.1, 0.2, 0.5, 1, 1.5, 2 and 3 MHz
  amp     2 MHz at 10, 20, 50 and 75 V of output amplitude (0.25-1.875 V at the input); the
          100 V point is the frequency sweep's
  check   design A at 100 kHz into 300 pF with the 0.25 ns largest step of the 1-2 MHz runs,
          against the 2 ns that hvamp_sim.sine_tran allows at 100 kHz (the step check)
  long3   the 3 MHz points again after 200 us of settling instead of 45 us (run separately; a
          check that they do not change)
  recheck the settling flag of every saved run re-evaluated from its waveform with
          hvamp_sim.period_powers, without simulating (run separately)

Every run settles for 45 us before ten periods are stored (hvamp_sim.check_sine).  For each
point: the amplitude, THD (harmonics 2-10), the second, third and fifth harmonics in dBc over
the last four periods, and the supply power.  Results go to ../sim/results/distortion_sweeps.json.

Usage: python distortion_sweeps.py [freq] [amp] [check] [design ...]   (default: all)
"""
import json
import math
import sys

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

RS = 47.0
DEV = "mje15034"
DESIGNS = {
    "A": ("vfa", dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)),
    "B": ("cfa", dict(ri=135, rx=3.3, rb1="2.827k", ilim=1, rf=1500, rg=38.46)),
    "C2": ("opc2", dict()),
}
FREQS = (1e5, 2e5, 5e5, 1e6, 1.5e6, 2e6, 3e6)
AMPS = (0.25, 0.5, 1.25, 1.875)
LOADS = (0, 300e-12)
OUT = H.RESULTS / "distortion_sweeps.json"


def harmonics(path, f0, settle=None):
    d = H.cols(path)
    t_end = H.sine_tran(f0, settle=settle)[0]
    tu = np.linspace(t_end - 4 / f0, t_end, 4096, endpoint=False)
    vo = np.interp(tu, d[:, 0], d[:, 1])
    spec = np.abs(np.fft.rfft(vo)) * 2 / len(tu)
    a1 = spec[4]
    return {f"h{k}_dBc": float(20 * math.log10(max(spec[4 * k], 1e-30) / a1)) for k in (2, 3, 5)}


def point(ng, key, f0, amp, tag_extra="", max_step=None, settle=None):
    design, over = DESIGNS[key]
    tag = f"_sweep_a{amp:g}{tag_extra}"
    sine = H.check_sine(ng, design, DEV, over=over, tag=tag, rs=RS, cls=LOADS, f0=f0, amp=amp,
                        max_step=max_step, settle=settle)
    rows = {}
    for cl in LOADS:
        k = f"{cl*1e12:g}pF"
        path = H.RUNS / "sine" / f"{design}{tag}_{DEV}" / f"cl{cl*1e12:g}p_{f0/1e6:g}MHz" / "sine.txt"
        r = sine[k]
        rows[k] = dict(amp_V=r["amp_out_V"], thd_pct=r["thd_pct"], p_supply_W=r["p_supply_W"],
                       settled=r["settled"], p_npn_first_last_W=r["p_npn_first_last_W"],
                       **harmonics(path, f0, settle))
    return rows


def save(res):
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


def recheck():
    """Re-evaluate the settling flag of every saved sweep run from its waveform with
    hvamp_sim.period_powers (each period resampled onto the same 500 points), without
    simulating again, and store it with the first and last periods' NPN dissipation."""
    res = json.loads(OUT.read_text(encoding="utf-8"))
    for key, (design, _) in DESIGNS.items():
        for kind, pts in res.get(key, {}).items():
            for pt, rows in pts.items():
                if kind == "freq":
                    f0, amp, extra, settle = float(pt.replace("MHz", "")) * 1e6, 2.5, "", None
                elif kind == "amp":
                    f0, amp, extra, settle = 2e6, float(pt.replace("V", "")), "", None
                else:
                    f0, amp, extra, settle = 3e6, 2.5, "_settle200u", 200e-6
                for load, r in rows.items():
                    path = (H.RUNS / "sine" / f"{design}_sweep_a{amp:g}{extra}_{DEV}" /
                            f"cl{float(load.replace('pF', '')):g}p_{f0/1e6:g}MHz" / "sine.txt")
                    pp = H.period_powers(H.cols(path), f0, settle or H.SINE_SETTLE, 1.0, 120.0)
                    r["p_npn_first_last_W"] = [pp[0], pp[-1]]
                    r["settled"] = abs(pp[-1] - pp[0]) <= 0.01 * abs(pp[-1]) + 0.05
                    if not r["settled"]:
                        print(f"NOT SETTLED: {key} {kind} {pt} {load}: {pp[0]:.3f} -> {pp[-1]:.3f} W")
    save(res)
    n = sum(1 for k in DESIGNS for pts in res.get(k, {}).values() for rows in pts.values() for _ in rows)
    print(f"rechecked {n} runs")


def main():
    args = sys.argv[1:]
    if "recheck" in args:
        recheck()
        return
    if "long3" in args:
        # a check that the 3 MHz points do not change when the runs settle for 200 us instead of
        # 45 us (design A's 0 pF run: the same amplitude, distortion and dissipation to four digits)
        models.prepare()
        ng = NgSpice()
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        for key in [a for a in args if a in DESIGNS] or list(DESIGNS):
            res.setdefault(key, {}).setdefault("long3", {})["3MHz_settle200us"] = point(
                ng, key, 3e6, 2.5, "_settle200u", settle=200e-6)
            save(res)
        return
    kinds = [a for a in args if a in ("freq", "amp", "check")] or ["freq", "amp", "check"]
    keys = [a for a in args if a in DESIGNS] or list(DESIGNS)
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if "check" in kinds:
        r = point(ng, "A", 1e5, 2.5, "_step0.25n", max_step=0.25e-9)["300pF"]
        res["check_A_100kHz_300pF_0.25ns"] = r
        save(res)
    for key in keys:
        if "freq" in kinds:
            for f0 in FREQS:
                res.setdefault(key, {}).setdefault("freq", {})[f"{f0/1e6:g}MHz"] = point(ng, key, f0, 2.5)
                save(res)
        if "amp" in kinds:
            for amp in AMPS:
                res.setdefault(key, {}).setdefault("amp", {})[f"{amp:g}V"] = point(ng, key, 2e6, amp)
                save(res)
    print("\ndesign  sweep  point     load    amplitude   THD      H2      H3      H5   (dBc)")
    for key in keys:
        for kind in ("freq", "amp"):
            for pt, rows in res.get(key, {}).get(kind, {}).items():
                for load, r in rows.items():
                    print(f"{key:6s} {kind:5s} {pt:>8s} {load:>7s}  {r['amp_V']:7.1f} V  {r['thd_pct']:6.3f} %  "
                          f"{r['h2_dBc']:6.1f}  {r['h3_dBc']:6.1f}  {r['h5_dBc']:6.1f}" + ("" if r["settled"] else "  NOT SETTLED"))
    if "check_A_100kHz_300pF_0.25ns" in res and "A" in res and "0.1MHz" in res["A"].get("freq", {}):
        a, b = res["A"]["freq"]["0.1MHz"]["300pF"], res["check_A_100kHz_300pF_0.25ns"]
        print(f"\nstep check, design A, 100 kHz, 300 pF: THD {a['thd_pct']:.4f} % (2 ns) against {b['thd_pct']:.4f} % "
              f"(0.25 ns); H2 {a['h2_dBc']:.1f}/{b['h2_dBc']:.1f}, H3 {a['h3_dBc']:.1f}/{b['h3_dBc']:.1f} dBc")


if __name__ == "__main__":
    main()
