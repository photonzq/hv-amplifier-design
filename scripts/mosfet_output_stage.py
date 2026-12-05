"""Designs A and C2 with a MOSFET output pair (Section 6.2 of the note).

The MJE15034/MJE15035 output pair is replaced by MOSFET source followers: the P-channel FQP3P50 with
either the N-channel FDP5N50NZ (onsemi's model of the die sold as the DPAK FDD5N50NZ) or the
FQP5N50C (hvamp_sim.py output devices 'fqp3p50_fdp5n50nz' and 'fqp3p50_fqp5n50c').  The front ends,
the drivers, CDD, the 1-ohm source resistors, the current limiters and RS stay as in Figure 2.
Three parts change, because the drivers' emitters are now two gate-source voltages apart:
  RD          430 ohm instead of 68 ohm: the model gate-source voltages at 50 mA put 7.9-8.5 V across
              it, so 430 ohm keeps the drivers' class-A current near the bipolar stage's 18.9 mA
              (Eq. 11 with V_GS in place of V_BE);
  RG15, RG16  gate stoppers between the drivers' emitters and the gates, 22 ohm (the 'gate' run
              shows the margin for 10-100 ohm);
  RB1         11.8-12.7 kohm for 50 mA of output idle current, because the spreader now spans two
              V_BE and two V_GS (9.2-9.8 V instead of 2.7 V); found by bisection ('bias').

Usage:
  python mosfet_output_stage.py bias    RB1 for 50 mA of idle current, each design and MOSFET pair
  python mosfet_output_stage.py loop    operating point, loop gain and phase budget per load (Eq. 37 and
                                        pole_budget.py's split), for the bipolar pair as well
  python mosfet_output_stage.py gate    design A's margin against the gate stopper (10-100 ohm)
  python mosfet_output_stage.py crss    design A's margin with 10 pF added from each gate to its drain
  python mosfet_output_stage.py swing   the output's clipping level (100 kHz into 300 pF, +-118 V asked
                                        for), every design and pair, the bipolar one included
  python mosfet_output_stage.py ro      the FDP5N50NZ pair with 0.82-ohm source resistors in designs A
                                        and C2 (RB1 re-trimmed, loop gain, AC, steps, sines), and the
                                        overload set of Section 5.4 for design A with 1 and 0.82 ohm
  python mosfet_output_stage.py large   AC response, steps, full-power sines, noise and (design A)
                                        the drivers' dissipation, MOSFET pairs
Each run takes seconds (loop, gate, crss) to a few minutes (large).  Results are merged into
../sim/results/mosfet_output_stage.json; the bipolar pair's large-signal numbers are Table 13's.
"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
import pole_budget as PB
from ngspice_shared import NgSpice

RS = 47.0
LOADS = (0, 300e-12, 1e-9, 10e-9)
A_BASE = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1)
DESIGNS = {"A": ("vfa", A_BASE), "C2": ("opc2", {})}
MOS = dict(rd=430, rgate=22)
PAIRS = {"bjt": ("mje15034", {}), "fdp": ("fqp3p50_fdp5n50nz", MOS), "fqp": ("fqp3p50_fqp5n50c", MOS)}
# RB1 for 50 mA of output idle current (the bipolar values are those of Figure 2, with the clamp
# across the drivers' link, from clamp_bias.py; the MOSFET values were found by 'bias'; set a value
# to None to search it again)
RB1 = {("A", "bjt"): "2.742k", ("C2", "bjt"): "2746",
       ("A", "fdp"): "12688", ("A", "fqp"): "11843", ("C2", "fdp"): "12703", ("C2", "fqp"): "11856"}
OUT = H.RESULTS / "mosfet_output_stage.json"
# the 0.82-ohm source-resistor variant of the FDP5N50NZ pair ('ro'); RB1 re-trimmed for 50 mA
# (None: searched by bisection in the run)
RO_EXTRA = dict(ro=0.82)
RB1_RO = {"A": "12663", "C2": "12678"}


def setup(dkey, pkey, extra=None):
    design, base = DESIGNS[dkey]
    dev, mos = PAIRS[pkey]
    over = dict(base, **mos)
    if RB1[(dkey, pkey)]:
        over["rb1"] = RB1[(dkey, pkey)]
    if extra:
        over.update(extra)
    return design, dev, over


def save(key, value):
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    old.setdefault(key, {}).update(value)
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(old, fh, default=str)


def op_values(ng, dkey, pkey, extra=None, tag="op"):
    """Operating point: output idle current, gate- (or base-) source voltages, the drivers' class-A
    current, the spreader voltage, the output offset and the supply power."""
    design, dev, over = setup(dkey, pkey, extra)
    p = H.amp_text(design, dev, over)[1]
    g1, g2 = ("x1.g1", "x1.g2") if p.get("rgate") else ("x1.d1", "x1.d2")
    # the idle current is the drop across RO1 divided by RO1's value (p['ro'], 1 ohm unless overridden)
    exprs = {"iq": "v(x1.o1)-v(outi)", "v_gs_n": f"v({g1})-v(x1.o1)", "v_sg_p": f"v(x1.o2)-v({g2})",
             "v_rd": "v(x1.d1)-v(x1.d2)", "v_bb": "v(x1.bp)-v(x1.bn)", "v_out": "v(out)",
             "i_vp": "i(vvp)", "i_vn": "i(vvn)", "i_vpl": "i(vvpl)", "i_vnl": "i(vvnl)"}
    body = H.bench(design, dev, "VIN in 0 DC 0\n", RS, 0, over)
    folder = H.RUNS / "mosfet_output_stage" / f"{dkey}_{pkey}_{tag}"
    errs = H.run(ng, H.write(folder, H.deck("op", dev, body, "op\n" + "".join(f"print {e}\n" for e in exprs.values())),
                             "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    vals = {}
    for k, e in exprs.items():
        m = re.search(re.escape(e) + r"\s*=\s*([-+0-9.eE]+)", log)
        vals[k] = float(m.group(1)) if m else float("nan")
    vals["iq"] = vals["iq"] / float(p["ro"])
    rr = H.rails(p)
    vals["p_idle_W"] = sum(abs(v * vals[f"i_{k}"]) for k, v in rr.items())
    vals["i_rd"] = vals["v_rd"] / float(p["rd"])
    vals["errors"] = errs
    return vals


def bias(ng):
    for (dkey, pkey) in [k for k, v in RB1.items() if v is None]:
        lo, hi = 8000.0, 15000.0
        for _ in range(16):
            mid = 0.5 * (lo + hi)
            iq = op_values(ng, dkey, pkey, dict(rb1=f"{mid:.6g}"), tag="bias")["iq"]
            if iq < 0.050:
                lo = mid
            else:
                hi = mid
        rb1 = round(0.5 * (lo + hi))
        v = op_values(ng, dkey, pkey, dict(rb1=str(rb1)), tag="bias")
        print(f"design {dkey}, pair {pkey}: RB1 = {rb1} ohm gives {v['iq'] * 1e3:.2f} mA "
              f"(V_GS {v['v_gs_n']:.2f} / {v['v_sg_p']:.2f} V, V_BB {v['v_bb']:.2f} V)", flush=True)
        save(f"{dkey}_{pkey}", dict(rb1=rb1))


def tune_rb1(ng, dkey, pkey, extra, lo, hi, tag):
    """Bisection on RB1 for 50 mA of output idle current with the overrides 'extra'."""
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        if op_values(ng, dkey, pkey, dict(extra, rb1=f"{mid:.6g}"), tag=tag)["iq"] < 0.050:
            lo = mid
        else:
            hi = mid
    return round(0.5 * (lo + hi))


def ro_variant(ng):
    """The FDP5N50NZ pair with 0.82-ohm source resistors (RO1, RO2), which raise the limiter's
    threshold by 1/0.82 (Eq. 17), in designs A and C2: RB1 re-trimmed for 50 mA, operating point,
    loop gain, AC, steps and sines.  For design A also the overload set of Section 5.4 (2 MHz
    full-scale sines into 1 nF and 10 nF, a +-100 V step into 10 nF), with 1 ohm and 0.82 ohm."""
    for dkey in ("A", "C2"):
        rb1 = RB1_RO[dkey] or tune_rb1(ng, dkey, "fdp", RO_EXTRA, 12000.0, 13400.0, "bias_ro0.82")
        extra = dict(RO_EXTRA, rb1=str(rb1))
        v = op_values(ng, dkey, "fdp", extra, tag="op_ro0.82")
        rb = float(rb1)
        v["iq_rb1_plus_1pct"] = op_values(ng, dkey, "fdp", dict(extra, rb1=f"{rb * 1.01:.6g}"), tag="rb1_1pct_ro0.82")["iq"]
        print(f"{dkey} fdp, R_O 0.82 ohm: RB1 = {rb1} ohm, Iq {v['iq'] * 1e3:.1f} mA "
              f"({v['iq_rb1_plus_1pct'] * 1e3:.1f} mA with RB1 + 1 %), V_BB {v['v_bb']:.2f} V", flush=True)
        res, curves = loop(ng, dkey, "fdp", extra, label="_ro0.82")
        design, dev, over = setup(dkey, "fdp", extra)
        tag = "_mos_fdp_ro0.82"
        r = dict(rb1=rb1, op=v, loop=res, loop_curves=curves)
        r["ac"] = H.check_ac(ng, design, dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9))
        r["step"] = H.check_step(ng, design, dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12))
        r["sine2"] = H.check_sine(ng, design, dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12), f0=2e6)
        r["sine1"] = H.check_sine(ng, design, dev, over=over, tag=tag, rs=RS, cls=(300e-12,), f0=1e6)
        save(f"{dkey}_fdp_ro0.82", r)
    out = {}
    for label, extra in (("ro1", {}), ("ro0.82", dict(RO_EXTRA, rb1=str(RB1_RO["A"] or load_rb1_ro("A"))))):
        design, dev, over = setup("A", "fdp", extra)
        tag = "_mos_fdp" + ("_ro0.82" if label == "ro0.82" else "")
        o = dict(sine=H.check_sine(ng, design, dev, over=over, tag=tag, rs=RS, cls=(1e-9, 10e-9), f0=2e6),
                 step=H.check_step(ng, design, dev, over=over, tag=tag, rs=RS, cls=(10e-9,)))
        out[label] = o
    save("A_fdp_overload", out)


def edge(ng):
    """The rising edge of design A's +-100 V step into 300 pF (as check_step) with the bipolar pair,
    and with the FDP5N50NZ pair at R_O = 1 ohm and 0.82 ohm, with the upper output device's
    source (emitter) resistor current and the limiter QL1's collector current saved (Figure 56)."""
    vecs = ["v(out)", "v(outi)", "v(x1.o1)", "@q.x1.ql1[ic]"]
    cases = (("bjt", {}), ("fdp", {}), ("fdp_ro0.82", dict(RO_EXTRA, rb1=str(RB1_RO["A"] or load_rb1_ro("A")))))
    for label, extra in cases:
        design, dev, over = setup("A", label.split("_")[0], extra)
        folder = H.RUNS / "mosfet_output_stage" / f"A_{label}_edge"
        body = H.bench(design, dev, "VIN in 0 DC 0 PULSE(-2.5 2.5 200n 1n 1n 1.8u 4u)\n", RS, 300e-12, over) + \
            H.op_nodeset(ng, design, dev, over, RS, vin0=-2.5)
        errs = H.run(ng, H.write(folder, H.deck("edge", dev, body, "save " + " ".join(vecs) +
                                                "\ntran 0.2n 1.2u 0 0.2n\nwrdata edge.txt " + " ".join(vecs)), "edge.cir"))
        d = H.cols(folder / "edge.txt")        # columns: time, v(out), v(outi), v(x1.o1), QL1's i_c
        ro = float(H.amp_text(design, dev, over)[1]["ro"])
        i_ro = (d[:, 3] - d[:, 2]) / ro
        k = np.argmax(np.gradient(d[:, 1], d[:, 0]))
        print(f"   A {label}: max slew {np.max(np.gradient(d[:, 1], d[:, 0])) / 1e6:.0f} V/us; at that instant RO1 carries "
              f"{i_ro[k] * 1e3:.0f} mA and the limiter {d[k, 4] * 1e3:.1f} mA; largest RO1 current "
              f"{np.max(i_ro) * 1e3:.0f} mA, largest limiter current {np.max(d[:, 4]) * 1e3:.1f} mA", errs or "", flush=True)


def load_rb1_ro(dkey):
    return json.loads(OUT.read_text(encoding="utf-8"))[f"{dkey}_fdp_ro0.82"]["rb1"]


def loop(ng, dkey, pkey, extra=None, loads=LOADS, label=""):
    design, dev, over = setup(dkey, pkey, extra)
    res, curves = {}, {}
    for cl in loads:
        o, c = PB.run_case(ng, f"mos_{dkey}_{pkey}{label}", design, over, cl, dev)
        mag, ph = np.array(c["mag_t"]), np.array(c["ph_t"])
        k180 = np.nonzero(ph <= -180)[0]
        o["gm_dB"] = float(-20 * math.log10(mag[k180[0]])) if k180.size else float("inf")
        res[f"{cl * 1e12:g}pF"] = o
        curves[f"{cl * 1e12:g}pF"] = dict(f=c["f"], mag_t=c["mag_t"], ph_t=c["ph_t"], lag_os=c["lag_os"])
        print(f"   {dkey} {pkey}{label} {cl * 1e12:6g} pF: crossover {o['f_c_MHz']:.2f} MHz, PM {o['pm_deg']:.1f} deg, "
              f"GM {o['gm_dB']:.1f} dB; lag at crossover: output stage {o['lag_os']:.1f}, front end "
              f"{o['lag_fe']:.1f}, feedback {o['lag_beta']:.1f} deg", flush=True)
    return res, curves


def swing(ng, dkey, pkey, f0=100e3, amp=2.95):
    """Largest output before clipping: a 100 kHz sine asking for +-118 V (40 x 2.95 V) into 300 pF;
    the extremes of outi over its second period."""
    design, dev, over = setup(dkey, pkey)
    folder = H.RUNS / "mosfet_output_stage" / f"{dkey}_{pkey}_swing_{amp:g}V"
    body = H.bench(design, dev, f"VIN in 0 DC 0 SIN(0 {amp:g} {f0:g})\n", RS, 300e-12, over) + \
        H.op_nodeset(ng, design, dev, over, RS)
    errs = H.run(ng, H.write(folder, H.deck("swing", dev, body,
                                            f"tran 2n {2 / f0:.6g} 0 2n\nwrdata swing.txt v(outi) v(out)"), "swing.cir"))
    d = H.cols(folder / "swing.txt")
    m = d[:, 0] > 1 / f0
    return dict(outi_max=float(d[m, 1].max()), outi_min=float(d[m, 1].min()), errors=errs)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return
    models.prepare()
    ng = NgSpice()
    what = args[0]
    if what == "bias":
        bias(ng)
        return
    if None in RB1.values():
        raise SystemExit("set RB1 from 'bias' first")
    if what == "loop":
        for dkey in DESIGNS:
            for pkey in PAIRS:
                v = op_values(ng, dkey, pkey)
                # how finely RB1 must be set: the idle current with RB1 1 % higher (Eq. 8)
                rb = float(str(setup(dkey, pkey)[2]["rb1"]).replace("k", "e3"))
                v["iq_rb1_plus_1pct"] = op_values(ng, dkey, pkey, dict(rb1=f"{rb * 1.01:.6g}"), tag="rb1_1pct")["iq"]
                print(f"{dkey} {pkey}: Iq {v['iq'] * 1e3:.1f} mA ({v['iq_rb1_plus_1pct'] * 1e3:.1f} mA with RB1 + 1 %), "
                      f"V_GS/V_BE {v['v_gs_n']:.2f}/{v['v_sg_p']:.2f} V, drivers {v['i_rd'] * 1e3:.1f} mA, "
                      f"V_BB {v['v_bb']:.2f} V, offset {v['v_out'] * 1e3:.0f} mV, idle {v['p_idle_W']:.1f} W",
                      v["errors"] or "", flush=True)
                res, curves = loop(ng, dkey, pkey)
                save(f"{dkey}_{pkey}", dict(op=v, loop=res, loop_curves=curves))
    elif what == "gate":
        out = {}
        for rg in (10, 22, 47, 100):
            res, _ = loop(ng, "A", "fdp", dict(rgate=rg), loads=(0, 10e-9), label=f"_rg{rg}")
            out[str(rg)] = res
        save("A_fdp_gate", out)
    elif what == "ro":
        ro_variant(ng)
    elif what == "edge":
        edge(ng)
    elif what == "swing":
        for dkey in DESIGNS:
            for pkey in PAIRS:
                r = swing(ng, dkey, pkey)
                print(f"   {dkey} {pkey}: clips at {r['outi_min']:.1f} / {r['outi_max']:.1f} V at outi "
                      f"(100 kHz, 300 pF, +-118 V asked for)", r["errors"] or "", flush=True)
                save(f"{dkey}_{pkey}", dict(swing=r))
    elif what == "crss":
        for pkey in ("fdp", "fqp"):
            res, _ = loop(ng, "A", pkey, dict(cgd_add="10p"), loads=(0, 300e-12, 10e-9), label="_cgd10p")
            save(f"A_{pkey}_crss", dict(cgd_add_10p=res))
    elif what == "large":
        for dkey in DESIGNS:
            for pkey in ("fdp", "fqp"):
                design, dev, over = setup(dkey, pkey)
                tag = f"_mos_{pkey}"
                r = dict(op_summary=H.check_op(ng, design, dev, over=over, tag=tag))
                r["ac"] = H.check_ac(ng, design, dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9))
                r["step"] = H.check_step(ng, design, dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12))
                r["sine2"] = H.check_sine(ng, design, dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12), f0=2e6)
                r["sine1"] = H.check_sine(ng, design, dev, over=over, tag=tag, rs=RS, cls=(300e-12,), f0=1e6)
                r["noise"] = H.check_noise(ng, design, dev, over=over, tag=tag, rs=RS)
                if design == "vfa":
                    r["ss_power"] = H.check_ss_power(ng, design, dev, over=over, tag=tag, rs=RS, cl=300e-12)
                save(f"{dkey}_{pkey}", dict(large=r))
    else:
        raise SystemExit(f"unknown command {what}")


if __name__ == "__main__":
    main()
