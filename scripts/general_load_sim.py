"""Design A with loads that are not a pure capacitance, behind cables left unterminated or terminated in
series: SPICE checks for Section 5.18.

Loads at the end of the cable (or at the output, without cable):
  C     300 pF;
  RC    a resistor R_T = 93 ohm in series with 300 pF at the load's end (series termination at the load);
  BVD   an illustrative piezo, Butterworth-Van Dyke model: C0 = 300 pF in parallel with the motional
        branch R_m, L_m, C_m, with C_m = 30 pF, series resonance f_s = 2 MHz and Q_m = 30, so that
        L_m = 1/((2 pi f_s)^2 C_m) = 211 uH and R_m = 2 pi f_s L_m / Q_m = 88.4 ohm.
R_S is the design's 47 ohm unless a case raises it to the cable's impedance (series termination at
the source).

Per case: the loop gain (cable as a lossless T element, as in cable_stability.loop), and for some
cases the +-5 V step and the full-power sine (cable as cable_stability's LC ladder).  The voltage
reported is the one across the load's capacitance (C, or C0 of the piezo).

Results go to ../sim/results/general_load_sim.json and _curves.json.

Usage: python general_load_sim.py [loop] [step] [sine]
"""
import json
import math
import re
import sys
import time

import numpy as np

import cable_options as CO
import cable_stability as CS
import hvamp_sim as H
import models
from ngspice_shared import NgSpice

OUT = H.RESULTS / "general_load_sim.json"
OUT_CURVES = H.RESULTS / "general_load_sim_curves.json"
F_S, Q_M, C_M, C_0 = 2e6, 30.0, 30e-12, 300e-12
L_M = 1 / ((2 * math.pi * F_S) ** 2 * C_M)
R_M = 2 * math.pi * F_S * L_M / Q_M
LOADS = {"C": ("C", 300e-12), "RC93": ("RC", 93.0, 300e-12), "BVD": ("BVD", C_0, R_M, L_M, C_M)}
# key: (cable or None, length, load key, R_S).  At 2 MHz, 23.8 m of RG-62 with 300 pF puts a short at the
# cable's input (omega l/v + arctan(omega C_L Z_0) = pi/2), and 24.4 m with 93 ohm in series with 300 pF
# turns the load's reflection to -|Gamma_L| there (the lowest input impedance, Z_0/S).
CASES = {
    "piezo, no cable": (None, 0.0, "BVD", 47.0),
    "piezo, RG-62 5 m": ("RG-62", 5.0, "BVD", 47.0),
    "RG-62 5 m, 300 pF": ("RG-62", 5.0, "C", 47.0),
    "RG-62 5 m, 93 ohm at the load": ("RG-62", 5.0, "RC93", 47.0),
    "RG-62 5 m, R_S = 93 ohm": ("RG-62", 5.0, "C", 93.0),
    "RG-62 23.8 m, 300 pF": ("RG-62", 23.8, "C", 47.0),
    "RG-62 24.4 m, 93 ohm at the load": ("RG-62", 24.4, "RC93", 47.0),
    "RG-62 23.8 m, R_S = 93 ohm": ("RG-62", 23.8, "C", 93.0),
}


def load_lines(key, node):
    spec = LOADS[key]
    if spec[0] == "C":
        return f"CL {node} 0 {spec[1]:g}\n", node
    if spec[0] == "RC":
        return f"RT {node} lrc {spec[1]:g}\nCL lrc 0 {spec[2]:g}\n", "lrc"
    c0, rm, lm, cm = spec[1:]
    return f"CL {node} 0 {c0:g}\nRM {node} bm1 {rm:.6g}\nLM bm1 bm2 {lm:.6g}\nCM bm2 0 {cm:g}\n", node


def with_load(body, case, ladder):
    cable, length, lkey, _ = case
    node = "lnd" if cable else "out"
    loadtxt, vnode = load_lines(lkey, node)
    if cable:
        cab = CS.ladder_lines((cable, length, 1e-15)) if ladder else CS.cable_lines((cable, length, 1e-15))
        cab = re.sub(r"^CL lnd 0 [^\n]*\n", "", cab, flags=re.M)
        repl = cab + loadtxt
    else:
        repl = loadtxt
    new, n = re.subn(r"^CL out 0 [^\n]*\n", repl, body, flags=re.M)
    assert n == 1
    return new, vnode


def loop(ng, key, case):
    rs = case[3]
    ns = H.op_nodeset(ng, "vfa", CS.DEV, CS.OVER, rs)
    folder = H.RUNS / "general_load" / f"loop_{CS.tag_of(key)}"
    sweep = "ac dec 50 10k 1g\n"
    bv, _ = with_load(H.bench("vfa", CS.DEV, "VIN in 0 DC 0\n", rs, 300e-12, CS.OVER, inject="v"), case, False)
    bi, _ = with_load(H.bench("vfa", CS.DEV, "VIN in 0 DC 0\n", rs, 300e-12, CS.OVER, inject="i"), case, False)
    H.run(ng, H.write(folder, H.deck("loop v", CS.DEV, bv + ns, sweep + "wrdata tv.txt v(outi) v(fbn)"), "tv.cir"))
    H.run(ng, H.write(folder, H.deck("loop i", CS.DEV, bi + ns, sweep + "wrdata ti.txt i(vinj) i(vm2)"), "ti.cir"))
    dv, di = H.cols(folder / "tv.txt"), H.cols(folder / "ti.txt")
    f = dv[:, 0]
    tv = -(dv[:, 1] + 1j * dv[:, 2]) / (dv[:, 3] + 1j * dv[:, 4])
    ti = (di[:, 1] + 1j * di[:, 2]) / (di[:, 3] + 1j * di[:, 4])
    t = (tv * ti - 1) / (tv + ti + 2)
    mag, ph = np.abs(t), np.degrees(np.unwrap(np.angle(t)))
    k = int(np.nonzero(mag < 1)[0][0])
    i180 = np.nonzero(ph <= -180)[0]
    cross = np.nonzero((mag[:-1] >= 1) & (mag[1:] < 1) | (mag[:-1] < 1) & (mag[1:] >= 1))[0]
    rec = dict(f_c_MHz=float(f[k] / 1e6), pm_deg=float(180 + ph[k]),
               gm_dB=float(-20 * math.log10(mag[i180[0]])) if i180.size else float("inf"), n_crossings=int(cross.size))
    print(f"loop {key}: crossover {rec['f_c_MHz']:.2f} MHz, PM {rec['pm_deg']:.1f} deg, GM {rec['gm_dB']:.1f} dB, "
          f"{rec['n_crossings']} crossing(s)", flush=True)
    return rec


def tran(ng, key, case, mode, f0=2e6):
    rs = case[3]
    if mode == "step":
        src, ctl, vin0, t_keep = "VIN in 0 DC 0 PULSE(-0.125 0.125 200n 1n 1n 1.8u 4u)\n", "tran 0.1n 2.4u 0 0.1n\n", -0.125, 0.0
    else:
        src = f"VIN in 0 DC 0 SIN(0 2.5 {f0:g})\n"
        t_end, ctl = H.sine_tran(f0)
        vin0, t_keep = 0.0, t_end - 4 / f0
    body, vnode = with_load(H.bench("vfa", CS.DEV, src, rs, 300e-12, CS.OVER), case, True)
    body += H.op_nodeset(ng, "vfa", CS.DEV, CS.OVER, rs, vin0=vin0) + H.INTERP
    folder = H.RUNS / "general_load" / f"{mode}_{CS.tag_of(key)}"
    errs = H.run(ng, H.write(folder, H.deck(f"{mode} {key}", CS.DEV, body,
                                            ctl + f"wrdata tr.txt v({vnode}) v(out) v(outi) v(x1.o1)"), "tr.cir"))
    d = H.cols(folder / "tr.txt")
    t, vl, vo, voi, vo1 = d[:, 0], d[:, 1], d[:, 2], d[:, 3], d[:, 4]
    i_rs = (voi - vo) / rs
    rec = dict(errors=errs, R_S=rs)
    if mode == "step":
        m = (t > 0.2e-6) & (t < 2.0e-6)
        v_end = float(np.median(vl[(t > 1.6e-6) & (t < 2.0e-6)]))
        v_start = float(np.median(vl[(t > 0.05e-6) & (t < 0.19e-6)]))
        dv = v_end - v_start
        band = 0.01 * abs(dv)
        outside = np.nonzero(np.abs(vl[m] - v_end) > band)[0]
        k10 = np.nonzero(vl[m] >= v_start + 0.1 * dv)[0]
        k90 = np.nonzero(vl[m] >= v_start + 0.9 * dv)[0]
        rec.update(overshoot_pct=float((vl[m].max() - v_end) / dv * 100),
                   settle_1pct_ns=float((t[m][outside[-1]] - 0.2e-6) * 1e9) if outside.size else 0.0,
                   rise_10_90_ns=float((t[m][k90[0]] - t[m][k10[0]]) * 1e9))
        print(f"step {key}: overshoot {rec['overshoot_pct']:.1f} %, 10-90 % {rec['rise_10_90_ns']:.0f} ns, "
              f"settles to 1 % in {rec['settle_1pct_ns']:.0f} ns", errs or "", flush=True)
    else:
        n = 4096
        tu = np.linspace(t_keep, t[-1], n, endpoint=False)
        spec = np.abs(np.fft.rfft(np.interp(tu, t, vl))) * 2 / n
        a1 = spec[4]
        thd = math.sqrt(sum(spec[4 * k] ** 2 for k in range(2, 11))) / a1
        iu = np.interp(tu, t, i_rs)
        ie1 = (np.interp(tu, t, vo1) - np.interp(tu, t, voi)) / 1.0
        p15 = float(np.mean((120.0 - np.interp(tu, t, vo1)) * ie1))
        rec.update(load_amp_V=float(a1), thd_pct=float(thd * 100), i_rs_peak_A=float(np.abs(iu).max()),
                   i_rs_rms_A=float(np.sqrt(np.mean(iu ** 2))), p_rs_W=float(np.mean(iu ** 2) * rs), p_npn_W=p15)
        print(f"sine {key} {f0/1e6:g} MHz: amplitude across the load's capacitance {a1:.1f} V, THD {thd*100:.2f} %, "
              f"current peak {rec['i_rs_peak_A']:.2f} A, R_S {rec['p_rs_W']:.1f} W, NPN output transistor {p15:.1f} W",
              errs or "", flush=True)
    keep = t >= t_keep
    dec = max(1, int(keep.sum() / 4000))
    return rec, dict(t=t[keep][::dec].tolist(), v_load=vl[keep][::dec].tolist(), i_rs=i_rs[keep][::dec].tolist())


def main():
    modes = sys.argv[1:] or ["loop", "step", "sine"]
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    cur = json.loads(OUT_CURVES.read_text(encoding="utf-8")) if OUT_CURVES.exists() else {}
    res["bvd"] = dict(C0_pF=C_0 * 1e12, Cm_pF=C_M * 1e12, Lm_uH=L_M * 1e6, Rm_ohm=R_M, f_s_MHz=F_S / 1e6, Q_m=Q_M)
    t0 = time.time()
    if "loop" in modes:
        res["loop"] = {k: loop(ng, k, c) for k, c in CASES.items()}
    if "step" in modes:
        res.setdefault("step", {}); cur.setdefault("step", {})
        for k in ("RG-62 5 m, 300 pF", "RG-62 5 m, 93 ohm at the load", "RG-62 5 m, R_S = 93 ohm"):
            res["step"][k], cur["step"][k] = tran(ng, k, CASES[k], "step")
    if "sine" in modes:
        res.setdefault("sine", {}); cur.setdefault("sine", {})
        for k in ("piezo, no cable", "piezo, RG-62 5 m", "RG-62 23.8 m, 300 pF", "RG-62 24.4 m, 93 ohm at the load",
                  "RG-62 23.8 m, R_S = 93 ohm"):
            res["sine"][k], cur["sine"][k] = tran(ng, k, CASES[k], "sine")
    OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
    OUT_CURVES.write_text(json.dumps(cur), encoding="utf-8", newline="\n")
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
