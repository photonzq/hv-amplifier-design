"""Section 5.13, Table 22 and Figure 31: the delayed fold-back limit simulated on design A (hvamp_sim option 'fold').

The network, per half (Section 5.13 and foldback_numbers.py): RF = 1.5 ohm in series with R_O = 1 ohm, so that
QF1 (2N3904) and QF2 (2N3906) sense 2.5 V/A; RFA = 330 ohm from the output transistor's emitter to QF's base,
RFB = 4.3 kOhm from the base to outi, RFC = 130 kOhm from the base to the rail on its side, CF = 33 nF from the base to
outi.  With G = 1/RFA + 1/RFB + 1/RFC: k_I = 2.5 ohm/(RFA G) = 2.32 V/A, k_V = 1/(RFC G) = 2.35 mV/V,
tau_f = CF/G = 10.1 us, and the fold line for a base-emitter voltage of 0.65 V is 0.281 A - 1.02 mA/V x V_CE.
QL1/QL2 sense R_O alone, as before.  RB1 is re-trimmed for 50 mA of idle current, since the emitter resistance per
side is now 2.5 ohm.

Cases:
  A        design A as in Table 5 (R_S = 47 ohm), the reference
  A_fold   design A with the fold, R_S = 47 ohm
  A_rf     design A with the sense resistors RF but without the fold transistors and their networks (diagnosis:
           separates what the larger emitter resistance does from what QF1/QF2 do); no fault runs
  A10      design A with R_S = 10 ohm and CC1 = CC2 = 5.6 pF (the large-stack variant of low_rs_sim.py), fault runs
           only (its specified operation is in low_rs_sim.py)
  A10_fold the same with the fold
  A_foldz, A10_foldz      A_fold and A10_fold with RZ = 4.7 ohm in series with each CF (foldback_loop.py)
  A_foldz10, A10_foldz10  the same with RZ = 10 ohm
  A_foldzd, A10_foldzd    RZ = 10 ohm and a diode in series with each fold transistor's collector
  A_cl, A10_cl            design A (A10: faults only) with 220 pF across each current limiter's base resistor RL
  A_foldzdl, A10_foldzdl  the full network: RZ = 10 ohm, the collector diodes and 220 pF across each RL
  Cases marked 'overload' (A, A_cl, A_foldzdl) also run the full-power 2 MHz sine into 1 nF (Section 5.4).

Checks (all cases unless noted):
  op       the operating point at 0 V and with the output held at +100 V and -100 V: idle current through each output
           transistor, the fold transistors' base-emitter voltages
  loop     loop gain for 0, 300 pF, 1 nF and 10 nF (pole_budget.run_case)
  ac       closed-loop response for 0, 300 pF and 1 nF (hvamp_sim.check_ac)
  step     +-100 V step, 0 and 300 pF (hvamp_sim.check_step)
  short    a DC command into a short behind R_S (1 mOhm), over 300 us: the NPN output transistor's current, V_CE
           and dissipation, for commands of 10, 50 and 100 V
  bigstep  a full-scale step from -100 V to +100 V into 1 uF, over 1.2 ms: the NPN's current, V_CE and dissipation
  sine     full-power 2 MHz sine, 0 and 300 pF (hvamp_sim.check_sine)
Each case runs in its own process, so in a fresh ngspice instance, and the sine runs come last: ngspice keeps the
'.options interp' of the sine decks for the rest of the session, and a later deck with a larger internal step than
its output step (the fault runs) then comes out with corrupted interpolated samples (design A's short peaked at 18 A
and 1052 V instead of 1.0 A and 52 V; 'unset interp' does not clear it).  The step runs are not affected (their
internal and output steps are equal), nor is a sine run that follows another (checked: identical numbers).
Results go to ../sim/results/foldback_sim.json (summary), ../sim/results/foldback_sim_curves.json (the fault runs'
curves, binned on a logarithmic time axis after the event) and the runs' folders under ../sim/runs/foldback/.
The fault runs' settled values are time-weighted averages (their internal steps are not uniform); the -3 dB
frequencies are also interpolated between sweep points (f3_interp_Hz), as in low_rs_sim.py.

Usage: python foldback_sim.py [case ...]
       python foldback_sim.py reread [case ...]   (re-analyses the stored runs, no simulation)
"""
import json
import math
import subprocess
import sys
import time

import numpy as np

import hvamp_sim as H
import low_rs_sim as LR
import models
import pole_budget as PB
import short_circuit_numbers as SC
from ngspice_shared import NgSpice

OUT = H.RESULTS / "foldback_sim.json"
DEV = "mje15034"
FOLD = dict(rf=1.5, ra=330, rb=4300, rc=130e3, cf="33n")
CASES = {
    "A": dict(rs=47.0, over=dict(PB.A)),
    "A_fold": dict(rs=47.0, over=dict(PB.A, fold=FOLD)),
    "A_rf": dict(rs=47.0, over=dict(PB.A, fold=dict(FOLD, qf=0)), faults=False),
    "A10": dict(rs=10.0, over=dict(PB.A, cc="5.6p"), specified=False),
    "A10_fold": dict(rs=10.0, over=dict(PB.A, cc="5.6p", fold=FOLD)),
    # with RZ in series with each CF, the zero that removes the fold loop's ringing (foldback_loop.py): 4.7 ohm and
    # 10 ohm
    "A_foldz": dict(rs=47.0, over=dict(PB.A, fold=dict(FOLD, rz="4.7"))),
    "A10_foldz": dict(rs=10.0, over=dict(PB.A, cc="5.6p", fold=dict(FOLD, rz="4.7"))),
    "A_foldz10": dict(rs=47.0, over=dict(PB.A, fold=dict(FOLD, rz="10"))),
    "A10_foldz10": dict(rs=10.0, over=dict(PB.A, cc="5.6p", fold=dict(FOLD, rz="10"))),
    # the same with a diode in series with each fold transistor's collector (hvamp_sim option 'dq')
    "A_foldzd": dict(rs=47.0, over=dict(PB.A, fold=dict(FOLD, rz="10", dq=1))),
    "A10_foldzd": dict(rs=10.0, over=dict(PB.A, cc="5.6p", fold=dict(FOLD, rz="10", dq=1))),
    # a 220 pF capacitor across each current limiter's base resistor RL (hvamp_sim option 'clead'), which steadies
    # the limiter's own loop (foldback_loop.py 'limiter clead'): on design A alone and with the full fold network
    "A_cl": dict(rs=47.0, over=dict(PB.A, clead="220p"), overload=True),
    "A10_cl": dict(rs=10.0, over=dict(PB.A, cc="5.6p", clead="220p"), specified=False),
    "A_foldzdl": dict(rs=47.0, over=dict(PB.A, clead="220p", fold=dict(FOLD, rz="10", dq=1)), overload=True),
    "A10_foldzdl": dict(rs=10.0, over=dict(PB.A, cc="5.6p", clead="220p", fold=dict(FOLD, rz="10", dq=1))),
}
CASES["A"]["overload"] = True     # design A's own 2 MHz overload into 1 nF, for comparison with the limiter's capacitor
CURVES = H.RESULTS / "foldback_sim_curves.json"
GEAR = ".options method=gear\n"   # the long fault runs: Gear integration (see short_case)
V_RAIL = 120.0


def r_sense(over):
    return float(over.get("ro", 1.0))


def op_point(ng, key, over, rs, vin):
    """Operating point with VIN = vin: idle current of each output transistor and QF's base-emitter voltage."""
    folder = H.RUNS / "foldback" / key / f"op_{vin:+g}"
    body = H.bench("vfa", DEV, f"VIN in 0 DC {vin:g}\n", rs, 0, over)
    fold = "fold" in over
    qf = fold and over["fold"].get("qf", 1)
    m1, m2 = ("v(x1.m1)", "v(x1.m2)") if fold else ("v(outi)", "v(outi)")
    pr = f"print v(out) v(x1.o1) {m1} v(x1.o2) {m2} v(outi)" + (" v(x1.bf1) v(x1.bf2)" if qf else "")
    errs = H.run(ng, H.write(folder, H.deck("op foldback", DEV, body, "op\n" + pr), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        import re
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    ro = r_sense(over)
    res = dict(v_out=val("v(out)"), i_npn=(val("v(x1.o1)") - val(m1)) / ro, i_pnp=(val(m2) - val("v(x1.o2)")) / ro,
               errors=errs)
    if qf:
        res["vbe_qf1"] = val("v(x1.bf1)") - val("v(outi)")
        res["vbe_qf2"] = val("v(outi)") - val("v(x1.bf2)")
    return res


def trim_rb1(ng, key, over, rs, target=0.050):
    lo, hi = 2400.0, 3600.0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        o = dict(over, rb1=f"{mid:.1f}")
        i = op_point(ng, key + "_trim", o, rs, 0.0)["i_npn"]
        if not math.isfinite(i):
            raise RuntimeError(f"{key}: no operating point at RB1 = {mid:.0f} ohm")
        lo, hi = (lo, mid) if i > target else (mid, hi)
    rb1 = 0.5 * (lo + hi)
    if min(rb1 - 2400.0, 3600.0 - rb1) < 5.0:
        raise RuntimeError(f"{key}: RB1 trim reached the end of its range ({rb1:.0f} ohm)")
    print(f"   {key}: RB1 = {rb1:.0f} ohm for {target * 1e3:.0f} mA", flush=True)
    return f"{rb1:.0f}"


def vecs(over):
    fold = "fold" in over
    qf = fold and over["fold"].get("qf", 1)
    return ["v(x1.o1)", "v(x1.m1)" if fold else "v(outi)", "v(outi)", "v(out)"] + (["v(x1.bf1)"] if qf else [])


def npn_wave(d, over):
    t = d[:, 0]
    i = (d[:, 1] - d[:, 2]) / r_sense(over)
    vce = V_RAIL - d[:, 1]
    return t, i, vce, d[:, 4]


def at(t, y, x):
    return float(np.interp(x, t, y))


def tmean(t, y, w):
    """Time-weighted mean of y over the samples selected by w (the fault runs' steps are not uniform)."""
    tt, yy = t[w], y[w]
    return float(np.trapezoid(yy, tt) / (tt[-1] - tt[0]))


def logbins(t, t0, y, n=400, t_min=10e-9):
    """Curve for a figure on a logarithmic time axis: time after the event t0 from t_min to the end in n bins, each
    with the time-weighted mean, minimum and maximum of y (so that an oscillation shows as a band); bins narrower
    than the stored step take the interpolated value."""
    tr = t - t0
    edges = np.geomspace(t_min, tr[-1], n + 1)
    out = dict(t=[], mean=[], min=[], max=[])
    for a, b in zip(edges[:-1], edges[1:]):
        w = (tr >= a) & (tr < b)
        if np.count_nonzero(w) >= 3:
            m, lo, hi = tmean(tr, y, w), float(y[w].min()), float(y[w].max())
        else:
            m = lo = hi = float(np.interp(np.sqrt(a * b), tr, y))
        out["t"].append(float(np.sqrt(a * b)))
        out["mean"].append(m)
        out["min"].append(lo)
        out["max"].append(hi)
    return out


def oscillation(t, i, t0, t_end, win=5e-6, ripple=0.02):
    """Ringing of the current after the event: the end of the last 5 us window in which the current, less a straight
    line fitted over the window (so that a steady rise or fall does not count), swings by more than 20 mA peak to
    peak ('sustained' if that is the last window); the swing and the period in the last 20 us of ringing."""
    edges = np.arange(t0 + 2e-6, t_end + 1e-12, win)
    pp = []
    for a in edges:
        w = (t >= a) & (t < a + win)
        if np.count_nonzero(w) < 4:
            pp.append(0.0)
            continue
        fit = np.polyval(np.polyfit(t[w] - a, i[w], 1), t[w] - a)
        pp.append(float(np.ptp(i[w] - fit)))
    ringing = [k for k, x in enumerate(pp) if x > ripple]
    if not ringing:
        return dict(rings=False)
    k = ringing[-1]
    stop = float(edges[k] + win)
    w = (t >= stop - 20e-6) & (t < stop)
    x = i[w] - tmean(t, i, w)
    zc = np.nonzero((x[:-1] < 0) & (x[1:] >= 0))[0]
    period = float(np.mean(np.diff(t[w][zc]))) if zc.size > 2 else float("nan")
    return dict(rings=True, sustained=bool(k == len(pp) - 1), until_us=(stop - t0) * 1e6,
                swing_A=[float(i[w].min()), float(i[w].max())], period_us=period * 1e6)


def analyse_short(folder, key, over, vcmd, errs):
    """The stored short-circuit run: peak, the settled point (time-weighted over the last 20 us, and over 60-160 us
    before any late oscillation), the ringing, the fold transistor's base-emitter voltage and the curve."""
    d = H.cols(folder / "short.txt")
    t, i, vce, _ = npn_wave(d, over)
    p = i * vce
    t0 = 1e-6
    res = dict(errors=errs, peak_i=float(i.max()), peak_p=float(p.max()),
               at={f"{x * 1e6:g} us": dict(i=at(t, i, x), vce=at(t, vce, x), p=at(t, p, x))
                   for x in (1.5e-6, 5e-6, 11e-6, 21e-6, 51e-6, 101e-6, 299e-6)},
               energy_100us_mJ=float(np.trapezoid(p[t < 101e-6], t[t < 101e-6]) * 1e3))
    for name, w in (("settled", t > 280e-6), ("plateau_60_160us", (t > 60e-6) & (t < 160e-6))):
        s = dict(i=tmean(t, i, w), vce=tmean(t, vce, w), p=tmean(t, p, w), i_min=float(i[w].min()),
                 i_max=float(i[w].max()))
        s["dc_ratio"] = s["i"] / SC.loglog(s["vce"], SC.MJE_DC)
        if d.shape[1] > 5:
            s["vbe_qf1"] = tmean(t, d[:, 5] - d[:, 3], w)
        res[name] = s
    res["ringing"] = oscillation(t, i, t0, t[-1])
    res["curve"] = logbins(t, t0, i)
    s, r = res["settled"], res["ringing"]
    ring = ("no ringing" if not r["rings"] else
            f"ringing {'sustained' if r['sustained'] else 'until %.0f us' % r['until_us']}, "
            f"{r['swing_A'][0]:.2f}..{r['swing_A'][1]:.2f} A, period {r['period_us']:.2f} us")
    print(f"   short {key}, {vcmd:g} V command: peak {res['peak_i']:.2f} A / {res['peak_p']:.0f} W; last 20 us "
          f"{s['i'] * 1e3:.0f} mA at {s['vce']:.1f} V = {s['p']:.1f} W ({s['dc_ratio']:.2f} of the DC line)"
          + (f", VBE(QF1) {s['vbe_qf1']:.3f} V" if "vbe_qf1" in s else "") + f"; {ring}", errs or "", flush=True)
    return res


def analyse_step(folder, key, over, errs, cl=1e-6):
    """The stored step into a large capacitor: peak, time above 0.5 A, time to 99 V, energy, window averages of
    the NPN's current against the DC line at the window's average V_CE, the fold transistor's start, the curve."""
    d = H.cols(folder / "step.txt")
    t, i, vce, vl = npn_wave(d, over)
    p = i * vce
    t0 = 10e-6
    k99 = np.nonzero(vl >= 99.0)[0]
    t99 = float(t[k99[0]] - t0) if k99.size else float("nan")
    hi = (i > 0.5) & (t > t0)
    t_hi = float(np.sum(np.diff(t)[hi[:-1]]))
    windows = {}
    for lo, up in ((2e-6, 40e-6), (40e-6, 100e-6), (100e-6, 300e-6), (300e-6, 600e-6), (600e-6, 900e-6)):
        w = (t >= t0 + lo) & (t < t0 + up)
        s = dict(i=tmean(t, i, w), vce=tmean(t, vce, w), p=tmean(t, p, w), i_min=float(i[w].min()),
                 i_max=float(i[w].max()), v_load=[float(vl[w][0]), float(vl[w][-1])])
        s["dc_ratio"] = s["i"] / SC.loglog(max(s["vce"], 13.0), SC.MJE_DC)
        windows[f"{lo * 1e6:g}-{up * 1e6:g} us"] = s
    res = dict(errors=errs, peak_i=float(i.max()), peak_p=float(p.max()), t_to_99V_ms=t99 * 1e3,
               t_above_0p5A_us=t_hi * 1e6, energy_mJ=float(np.trapezoid(p[t > t0 - 1e-6], t[t > t0 - 1e-6]) * 1e3),
               windows=windows, ringing=oscillation(t, i, t0, t0 + 300e-6), curve=logbins(t, t0, i))
    if d.shape[1] > 5:
        vbe = d[:, 5] - d[:, 3]
        on = np.nonzero((vbe > 0.65) & (t > t0))[0]
        res["vbe_qf1_before"] = float(vbe[t < t0][-1])
        res["qf1_above_0p65V_after_us"] = float(t[on[0]] - t0) * 1e6 if on.size else float("nan")
    print(f"   step into {cl * 1e6:g} uF, {key}: peak {res['peak_i']:.2f} A / {res['peak_p']:.0f} W, above 0.5 A for "
          f"{res['t_above_0p5A_us']:.1f} us, 99 V after {res['t_to_99V_ms']:.3f} ms, energy {res['energy_mJ']:.1f} mJ; "
          + "; ".join(f"{k}: {s['i'] * 1e3:.0f} mA at {s['vce']:.0f} V ({s['dc_ratio']:.2f} of the DC line)"
                      for k, s in windows.items()), errs or "", flush=True)
    return res


def short_case(ng, key, over, rs, vcmd):
    folder = H.RUNS / "foldback" / key / f"short_{vcmd:g}V"
    src = f"VIN in 0 DC 0 PULSE(0 {vcmd / 40:g} 1u 20n 20n 1 2)\n"
    # the short is a 1 mOhm resistor after R_S, and the long runs use Gear integration; the first attempts, with a 1 F
    # capacitor as the short and the trapezoidal method, gave runaway values, but they ran after sine decks in the same
    # ngspice instance (see the module's docstring), so whether either choice fails on its own is not known
    body = (H.bench("vfa", DEV, src, rs, 0, over) + "RSHORT out 0 1m\n" + GEAR
            + H.op_nodeset(ng, "vfa", DEV, over, rs))
    errs = H.run(ng, H.write(folder, H.deck("short", DEV, body, "tran 2n 300u 0 5n\nwrdata short.txt "
                                            + " ".join(vecs(over))), "short.cir"))
    return analyse_short(folder, key, over, vcmd, errs)


def bigstep_case(ng, key, over, rs, cl=1e-6):
    folder = H.RUNS / "foldback" / key / f"bigstep_{cl * 1e6:g}uF"
    src = "VIN in 0 DC -2.5 PULSE(-2.5 2.5 10u 20n 20n 1 2)\n"
    body = H.bench("vfa", DEV, src, rs, cl, over) + GEAR + H.op_nodeset(ng, "vfa", DEV, over, rs, vin0=-2.5)
    errs = H.run(ng, H.write(folder, H.deck("bigstep", DEV, body, "tran 5n 1.2m 0 10n\nwrdata step.txt "
                                            + " ".join(vecs(over))), "step.cir"))
    return analyse_step(folder, key, over, errs, cl)


def ac_interp(key):
    """-3 dB frequencies interpolated between the sweep points of hvamp_sim.check_ac's stored sweeps (50 points
    per decade; the check reads the first point past -3 dB, up to 4.7 % high), as in low_rs_sim.py."""
    out = {}
    for cl in (0, 300, 1000):
        f = H.RUNS / "ac" / f"vfa_foldback_{key}_{DEV}" / f"cl{cl}p" / "ac.txt"
        if f.exists():
            d = H.cols(f)
            out[f"{cl}pF"] = LR.f3_interp(d[:, 0], np.abs(d[:, 1] + 1j * d[:, 2]))
    return out


def run_case(ng, key, spec):
    rs = spec["rs"]
    over = dict(spec["over"])
    rec = dict(rs=rs)
    if "fold" in over:
        over["rb1"] = trim_rb1(ng, key, over, rs)
    rec["over"] = {k: v for k, v in over.items()}
    rec["op"] = {f"{v:+g}": op_point(ng, key, over, rs, v) for v in (0.0, 2.5, -2.5)}
    for v, o in rec["op"].items():
        print(f"   op {key} VIN {v}: out {o['v_out']:.2f} V, I(NPN) {o['i_npn'] * 1e3:.1f} mA, I(PNP) "
              f"{o['i_pnp'] * 1e3:.1f} mA" + (f", VBE(QF1) {o['vbe_qf1']:.3f} V, VBE(QF2) {o['vbe_qf2']:.3f} V"
                                              if "vbe_qf1" in o else ""), flush=True)
    tag = f"_foldback_{key}"
    if spec.get("specified", True):
        PB.RS = rs
        rec["loop"] = {}
        for cl in (0, 300e-12, 1e-9, 10e-9):
            o, _ = PB.run_case(ng, f"foldback_{key}", "vfa", over, cl)
            rec["loop"][f"{cl * 1e12:g}pF"] = o
            print(f"   loop {key} {cl * 1e12:g} pF: crossover {o['f_c_MHz']:.2f} MHz, PM {o['pm_deg']:.1f} deg",
                  flush=True)
        PB.RS = 47.0
        rec["ac"] = H.check_ac(ng, "vfa", DEV, over=over, tag=tag, rs=rs, cls=(0, 300e-12, 1e-9))
        rec["f3_interp_Hz"] = ac_interp(key)
        rec["step"] = H.check_step(ng, "vfa", DEV, over=over, tag=tag, rs=rs, cls=(0, 300e-12))
    # the fault runs before any deck with '.options interp' (see the module's docstring)
    if spec.get("faults", True):
        rec["short"] = {f"{v:g}V": short_case(ng, key, over, rs, v) for v in (10.0, 50.0, 100.0)}
        rec["bigstep_1uF"] = bigstep_case(ng, key, over, rs)
    if spec.get("specified", True):
        # 'overload': also the full-power 2 MHz sine into 1 nF, where the current limiter acts (Section 5.4)
        cls = (0, 300e-12) + ((1e-9,) if spec.get("overload") else ())
        rec["sine2M"] = H.check_sine(ng, "vfa", DEV, over=over, tag=tag, rs=rs, cls=cls, f0=2e6)
        if "fold" in over:
            # check_sine takes each output transistor's current as the drop from its emitter to outi divided by
            # R_O; with the fold that drop spans R_O + RF, so the dissipations it reports are scaled back here
            k = r_sense(over) / (r_sense(over) + float(over["fold"]["rf"]))
            for v in rec["sine2M"].values():
                for q in ("p_out_npn_W", "p_out_pnp_W", "peak_inst_npn_W"):
                    v[q] *= k
                v["p_npn_first_last_W"] = [x * k for x in v["p_npn_first_last_W"]]
                print(f"   corrected for the sense resistor: P(out NPN/PNP) {v['p_out_npn_W']:.1f}/"
                      f"{v['p_out_pnp_W']:.1f} W, peak NPN {v['peak_inst_npn_W']:.1f} W", flush=True)
    return rec


def run_one(key):
    """One case in this process's own ngspice instance; the results are merged into the summary files."""
    models.prepare()
    ng = NgSpice()
    t0 = time.time()
    print(f"\n=== {key}", flush=True)
    rec = run_case(ng, key, CASES[key])
    rec["seconds"] = time.time() - t0
    cur = {}
    for name, r in list(rec.get("short", {}).items()) + [("bigstep_1uF", rec.get("bigstep_1uF"))]:
        if r and "curve" in r:
            cur[name] = r.pop("curve")
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    curves = json.loads(CURVES.read_text(encoding="utf-8")) if CURVES.exists() else {}
    res[key] = rec
    if cur:
        curves[key] = cur
    OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
    CURVES.write_text(json.dumps(curves), encoding="utf-8", newline="\n")
    print(f"=== {key} done in {rec['seconds']:.0f} s", flush=True)


def reread(keys):
    """Recomputes the interpolated -3 dB frequencies, the fault runs' analysis and their curves from the stored runs
    under ../sim/runs (no simulation); the operating points, loop, step and sine results stay as stored."""
    res = json.loads(OUT.read_text(encoding="utf-8"))
    curves = json.loads(CURVES.read_text(encoding="utf-8")) if CURVES.exists() else {}
    for key in keys:
        print(f"\n=== {key} (reread)", flush=True)
        rec, spec = res[key], CASES[key]
        over = dict(spec["over"], **({"rb1": rec["over"]["rb1"]} if "rb1" in rec["over"] else {}))
        if spec.get("specified", True):
            rec["f3_interp_Hz"] = ac_interp(key)
            print("   f3 interpolated: " + ", ".join(f"{k} {v / 1e6:.2f} MHz" for k, v in rec["f3_interp_Hz"].items()))
        if spec.get("faults", True):
            base = H.RUNS / "foldback" / key
            rec["short"] = {f"{v:g}V": analyse_short(base / f"short_{v:g}V", key, over, v,
                                                     rec.get("short", {}).get(f"{v:g}V", {}).get("errors", []))
                            for v in (10.0, 50.0, 100.0)}
            rec["bigstep_1uF"] = analyse_step(base / "bigstep_1uF", key, over,
                                              rec.get("bigstep_1uF", {}).get("errors", []))
            curves[key] = {name: r.pop("curve") for name, r in
                           list(rec["short"].items()) + [("bigstep_1uF", rec["bigstep_1uF"])]}
    OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
    CURVES.write_text(json.dumps(curves), encoding="utf-8", newline="\n")


def main():
    args = sys.argv[1:]
    if args[:1] == ["--one"]:
        run_one(args[1])
        return
    if args[:1] == ["reread"]:
        reread(args[1:] or list(CASES))
        return
    for key in args or list(CASES):
        # a fresh process, so a fresh ngspice instance, for every case (see the module's docstring)
        subprocess.run([sys.executable, __file__, "--one", key], check=True)


if __name__ == "__main__":
    main()
