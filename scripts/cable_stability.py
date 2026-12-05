"""Design A driving a long cable that is not terminated: the amplifier's closed-loop output impedance
as the criterion for stability with any passive cable and load, and simulations with lossless
cables between R_S and the load.

The amplifier is linear and stable without load, so at outi it is a Thevenin source V_th(s) behind
its closed-loop output impedance Z_o(s).  Loaded by R_S in series with a cable and its load, of input
impedance Z_c(s), the loaded system's poles are the zeros of Z_o(s) + R_S + Z_c(s).  A lossless cable
ending in a capacitor has Z_c(j omega) = jX on the imaginary axis, and lossy cables or resistive loads
have Re Z_c > 0.  A zero can cross onto the j omega axis only where Re Z_o(j omega) = -(R_S + Re Z_c),
so if Re Z_o(j omega) > -R_S at every frequency, no passive cable and load of any length, impedance or
reflection can make the amplifier oscillate.  Mode 'zout' measures Z_o: the input grounded, R_S left
open at its far end (no load), 1 A of AC current injected into outi.

Mode 'loop' repeats pole_budget.run_case's Middlebrook double injection with a lossless line
(ngspice T element, Z0 and TD from the cable's capacitance per metre) inserted between R_S and the
load.  Mode 'step' applies a +-5 V output step (input +-0.125 V) and records the load's voltage and
the current in R_S; mode 'sine' runs the full-power 2 MHz sine (input 2.5 V) and records the load's
voltage, the current in R_S, the output transistors' dissipation and the current limiter's action.
In the transient modes the cable is a ladder of 0.1 m sections of series L and shunt C (ladder_lines),
because ngspice's lossless T element stalls there with a time step too small.

Cables (cable_options.CABLES): RG-58 1 m, 5 m and 21.8 m (whose input looks like a short at 2 MHz:
omega l / v + arctan(omega C_L Z0) = pi/2), RG-114 2.25 m (input short near the crossover, 7 MHz) and
5 m, RG-62 5 m, and RG-58 5 m with no load.  C_L = 300 pF unless stated.

Results go to ../sim/results/cable_stability.json (and _curves.json).

Usage: python cable_stability.py [zout] [loop] [step] [sine]
"""
import json
import math
import re
import sys
import time

import numpy as np

import cable_options as CO
import hvamp_sim as H
import models
import pole_budget as PB
from ngspice_shared import NgSpice

DEV = "mje15034"
RS = 47.0
OVER = dict(PB.A)
OUT = H.RESULTS / "cable_stability.json"
OUT_CURVES = H.RESULTS / "cable_stability_curves.json"
CASES = {
    "none": None,
    "RG-58 1 m": ("RG-58", 1.0, 300e-12),
    "RG-58 5 m": ("RG-58", 5.0, 300e-12),
    "RG-58 21.8 m": ("RG-58", 21.8, 300e-12),
    "RG-114 2.25 m": ("RG-114", 2.25, 300e-12),
    "RG-114 5 m": ("RG-114", 5.0, 300e-12),
    "RG-62 5 m": ("RG-62", 5.0, 300e-12),
    "RG-58 5 m, no load": ("RG-58", 5.0, 0.0),
}


def cable_lines(case):
    name, length, cl = case
    z0, cp = CO.CABLES[name]
    v = 1 / (z0 * cp * 1e-12)
    return (f"TCAB out 0 lnd 0 Z0={z0:g} TD={length / v:.6g}\n"
            + (f"CL lnd 0 {cl:g}\n" if cl > 0 else "CL lnd 0 1f\n"))


def ladder_lines(case, seg=0.1, r_per_m=0.014):
    """The cable as N sections of series L' l/N (with the copper's 0.014 ohm/m) and shunt C' l/N, for
    the transient runs, in which ngspice's lossless T element stalls.  Sections of 0.1 m put the
    ladder's cut-off near 600 MHz for RG-58, far above the amplifier's band."""
    name, length, cl = case
    z0, cp = CO.CABLES[name]
    n = max(10, math.ceil(length / seg))
    ls, cs, rs = z0 ** 2 * cp * 1e-12 * length / n, cp * 1e-12 * length / n, r_per_m * length / n
    s, prev = "", "out"
    for k in range(1, n + 1):
        node = "lnd" if k == n else f"cb{k}"
        s += f"RCB{k} {prev} cm{k} {rs:.4g}\nLCB{k} cm{k} {node} {ls:.6g}\nCCB{k} {node} 0 {cs:.6g}\n"
        prev = node
    return s + (f"CL lnd 0 {cl:g}\n" if cl > 0 else "CL lnd 0 1f\n")


def with_cable(body, case, ladder=False):
    if case is None:
        return body
    new, n = re.subn(r"^CL out 0 [^\n]*\n", ladder_lines(case) if ladder else cable_lines(case), body, flags=re.M)
    assert n == 1
    return new


def tag_of(key):
    return key.replace(" ", "_").replace(",", "").replace(".", "p")


def zout(ng):
    body = (H.bench("vfa", DEV, "VIN in 0 DC 0 AC 0\n", RS, 0.0, OVER) + "IZ 0 outi DC 0 AC 1\n"
            + H.op_nodeset(ng, "vfa", DEV, OVER, RS))
    folder = H.RUNS / "cable_stability" / "zout"
    H.run(ng, H.write(folder, H.deck("zout", DEV, body, "ac dec 50 1k 1g\nwrdata zo.txt v(outi)"), "zo.cir"))
    d = H.cols(folder / "zo.txt")
    f, z = d[:, 0], d[:, 1] + 1j * d[:, 2]
    k = int(np.argmin(z.real))
    rec = dict(re_min_ohm=float(z.real[k]), f_re_min_MHz=float(f[k] / 1e6),
               margin_ohm=float(z.real.min() + RS),
               at={f"{x:g} MHz": [float(np.interp(x * 1e6, f, z.real)), float(np.interp(x * 1e6, f, z.imag))]
                   for x in (0.1, 1, 2, 5, 7, 10, 20, 50, 100, 200, 500)})
    # the worst passive load at each frequency: Z_c = -j Im Z_o, so that |Z_o + R_S + Z_c| = R_S + Re Z_o
    worst = 1 / np.maximum(z.real + RS, 1e-9)
    rec["worst_current_per_100V_A_max"] = float(100 * worst.max())
    print(f"Z_o: min Re {rec['re_min_ohm']:.1f} ohm at {rec['f_re_min_MHz']:.1f} MHz; margin Re Z_o + R_S >= "
          f"{rec['margin_ohm']:.1f} ohm; at selected frequencies (Re, Im): "
          + ", ".join(f"{a}: {b[0]:.1f}{b[1]:+.1f}j" for a, b in rec["at"].items()), flush=True)
    return rec, dict(f=f.tolist(), re=z.real.tolist(), im=z.imag.tolist())


def loop(ng, key, case, cl_default=300e-12):
    cl = case[2] if case else cl_default
    ns = H.op_nodeset(ng, "vfa", DEV, OVER, RS)
    folder = H.RUNS / "cable_stability" / f"loop_{tag_of(key)}"
    sweep = "ac dec 50 10k 1g\n"
    bv = with_cable(H.bench("vfa", DEV, "VIN in 0 DC 0\n", RS, cl if cl > 0 else 0.0, OVER, inject="v"), case) + ns
    bi = with_cable(H.bench("vfa", DEV, "VIN in 0 DC 0\n", RS, cl if cl > 0 else 0.0, OVER, inject="i"), case) + ns
    H.run(ng, H.write(folder, H.deck("loop v", DEV, bv, sweep + "wrdata tv.txt v(outi) v(fbn)"), "tv.cir"))
    H.run(ng, H.write(folder, H.deck("loop i", DEV, bi, sweep + "wrdata ti.txt i(vinj) i(vm2)"), "ti.cir"))
    dv, di = H.cols(folder / "tv.txt"), H.cols(folder / "ti.txt")
    f = dv[:, 0]
    tv = -(dv[:, 1] + 1j * dv[:, 2]) / (dv[:, 3] + 1j * dv[:, 4])
    ti = (di[:, 1] + 1j * di[:, 2]) / (di[:, 3] + 1j * di[:, 4])
    t = (tv * ti - 1) / (tv + ti + 2)
    mag, ph = np.abs(t), np.degrees(np.unwrap(np.angle(t)))
    k = int(np.nonzero(mag < 1)[0][0])
    i180 = np.nonzero(ph <= -180)[0]
    rec = dict(f_c_MHz=float(f[k] / 1e6), pm_deg=float(180 + ph[k]),
               gm_dB=float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf"),
               t_2MHz=float(np.interp(math.log10(2e6), np.log10(f), mag)))
    # every unity crossing (a resonant load can make |T| cross 1 more than once)
    cross = np.nonzero((mag[:-1] >= 1) & (mag[1:] < 1) | (mag[:-1] < 1) & (mag[1:] >= 1))[0]
    rec["crossings"] = [[float(f[c] / 1e6), float(180 + ph[c])] for c in cross]
    print(f"loop {key}: crossover {rec['f_c_MHz']:.2f} MHz, PM {rec['pm_deg']:.1f} deg, GM {rec['gm_dB']:.1f} dB, "
          f"crossings (MHz, margin): {[(round(a, 2), round(b, 1)) for a, b in rec['crossings']]}", flush=True)
    return rec, dict(f=f.tolist(), mag=mag.tolist(), ph=ph.tolist())


def tran(ng, key, case, mode):
    cl = case[2] if case else 300e-12
    if mode == "step":
        amp, src = 0.125, "VIN in 0 DC 0 PULSE(-0.125 0.125 200n 1n 1n 1.8u 4u)\n"
        ctl = "tran 0.1n 2.4u 0 0.1n\n"
        t_keep = 0.0
        vin0 = -amp
    else:
        amp, f0 = 2.5, 2e6
        src = f"VIN in 0 DC 0 SIN(0 {amp:g} {f0:g})\n"
        t_end, ctl = H.sine_tran(f0)
        t_keep = t_end - 4 / f0
        vin0 = 0.0
    load = "v(lnd)" if case else "v(out)"
    body = (with_cable(H.bench("vfa", DEV, src, RS, cl if cl > 0 else 0.0, OVER), case, ladder=True)
            + H.op_nodeset(ng, "vfa", DEV, OVER, RS, vin0=vin0) + H.INTERP)
    folder = H.RUNS / "cable_stability" / f"{mode}_{tag_of(key)}"
    vecs = f"{load} v(out) v(outi) v(x1.o1) v(x1.o2) i(vvp) i(vvn)"
    errs = H.run(ng, H.write(folder, H.deck(f"{mode} {key}", DEV, body, ctl + "wrdata tr.txt " + vecs), "tr.cir"))
    d = H.cols(folder / "tr.txt")
    t = d[:, 0]
    vl, vo, voi, vo1, vo2 = d[:, 1], d[:, 2], d[:, 3], d[:, 4], d[:, 5]
    i_rs = (voi - vo) / RS
    rec = dict(errors=errs)
    if mode == "step":
        m = (t > 0.2e-6) & (t < 2.0e-6)
        v_end = float(np.median(vl[(t > 1.6e-6) & (t < 2.0e-6)]))
        v_start = float(np.median(vl[(t > 0.05e-6) & (t < 0.19e-6)]))
        dv = v_end - v_start
        rec.update(overshoot_pct=float((vl[m].max() - v_end) / dv * 100), i_rs_peak_A=float(np.abs(i_rs[m]).max()))
        band = 0.01 * abs(dv)
        outside = np.nonzero(np.abs(vl[m] - v_end) > band)[0]
        rec["settle_1pct_ns"] = float((t[m][outside[-1]] - 0.2e-6) * 1e9) if outside.size else 0.0
        print(f"step {key}: load overshoot {rec['overshoot_pct']:.1f} %, settles to 1 % in {rec['settle_1pct_ns']:.0f} ns, "
              f"peak current {rec['i_rs_peak_A']*1e3:.0f} mA", errs or "", flush=True)
    else:
        n = 4096
        tu = np.linspace(t_keep, t[-1], n, endpoint=False)
        vlu = np.interp(tu, t, vl)
        spec = np.abs(np.fft.rfft(vlu)) * 2 / n
        a1 = spec[4]
        thd = math.sqrt(sum(spec[4 * k] ** 2 for k in range(2, 11))) / a1
        iu = np.interp(tu, t, i_rs)
        ie1 = (np.interp(tu, t, vo1) - np.interp(tu, t, voi)) / 1.0
        p15 = float(np.mean((120.0 - np.interp(tu, t, vo1)) * ie1))
        rec.update(load_amp_V=float(a1), thd_pct=float(thd * 100), i_rs_peak_A=float(np.abs(iu).max()),
                   i_rs_rms_A=float(np.sqrt(np.mean(iu ** 2))), p_npn_W=p15)
        print(f"sine {key}: load amplitude {a1:.1f} V, THD {thd*100:.2f} %, current peak {rec['i_rs_peak_A']:.2f} A, "
              f"rms {rec['i_rs_rms_A']:.2f} A, NPN output transistor {p15:.1f} W", errs or "", flush=True)
    keep = t >= (t_keep if mode == "sine" else 0.0)
    step_dec = max(1, int(keep.sum() / 4000))
    curves = dict(t=t[keep][::step_dec].tolist(), v_load=vl[keep][::step_dec].tolist(),
                  i_rs=i_rs[keep][::step_dec].tolist(), v_outi=voi[keep][::step_dec].tolist())
    return rec, curves


def main():
    modes = sys.argv[1:] or ["zout", "loop", "step", "sine"]
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    cur = json.loads(OUT_CURVES.read_text(encoding="utf-8")) if OUT_CURVES.exists() else {}
    t0 = time.time()
    if "zout" in modes:
        res["zout"], cur["zout"] = zout(ng)
    if "loop" in modes:
        res.setdefault("loop", {}); cur.setdefault("loop", {})
        for key, case in CASES.items():
            res["loop"][key], cur["loop"][key] = loop(ng, key, case)
    for mode, keys in (("step", ("none", "RG-58 5 m", "RG-114 5 m", "RG-62 5 m")),
                       ("sine", ("none", "RG-58 1 m", "RG-58 5 m", "RG-58 21.8 m", "RG-114 5 m"))):
        if mode in modes:
            res.setdefault(mode, {}); cur.setdefault(mode, {})
            for key in keys:
                res[mode][key], cur[mode][key] = tran(ng, key, CASES[key], mode)
                OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
                OUT_CURVES.write_text(json.dumps(cur), encoding="utf-8", newline="\n")
    OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
    OUT_CURVES.write_text(json.dumps(cur), encoding="utf-8", newline="\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
