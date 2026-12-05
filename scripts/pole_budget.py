"""Where the loop's phase goes: the loop gain of designs A and B split into its blocks.

The loop is broken between the output-stage node outi and RF, as in check_loop.  Middlebrook's
double injection gives the true loop gain T and the phase margin.  The voltage-injection run also
saves the internal nodes, so the loop can be written as a product of block transfers:

    T_v = beta * H_fe * A_os,  beta = v(inn)/v(fbn),  H_fe = v(bp)/(-v(inn)),  A_os = v(outi)/v(bp),

the feedback network, the front end (input stage, voltage amplifier and the integrating node) and
the output stage.  For design A the front end is split once more at a1 (the input pair's load):
H_in = v(a1)/(-v(inn)) and H_vas = v(bp)/v(a1).  Each block's phase lag beyond its ideal value
(0 deg, or -90 deg for the integrator) is printed at the crossover, with the frequency of the
single pole that would cost the same lag there, f_eq = f_c / tan(lag).  The front end's DC gain
and -45 deg frequency give the dominant pole.  Results go to ../sim/results/pole_budget.json.

Runs two small AC sweeps per load (seconds each).

Usage: python pole_budget.py
"""
import json
import math

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
B = dict(ri=135, rx=3.3, rb1="2.827k", ilim=1, rf=1500, rg=38.46)
DESIGNS = [("A", "vfa", A, (0, 300e-12, 1e-9, 10e-9)), ("B", "cfa", B, (0, 300e-12, 10e-9))]
RS = 47.0


def ph(z):
    return np.degrees(np.unwrap(np.angle(z)))


def at(f, y, f0):
    return float(np.interp(math.log10(f0), np.log10(f), y))


def run_case(ng, tag, design, over, cl, dev="mje15034"):
    """One load: the loop gain and its blocks.  dev is the output pair (hvamp_sim.OUTPUT_DEVICES);
    mosfet_output_stage.py calls this with the MOSFET pairs."""
    ns = H.op_nodeset(ng, design, dev, over, RS)
    folder = H.RUNS / "pole_budget" / f"{tag}_cl{cl*1e12:g}p"
    sweep = "ac dec 50 100 1g\n"
    vecs = ["v(outi)", "v(fbn)", "v(inn)", "v(x1.bp)", "v(x1.bn)"] + (["v(x1.a1)"] if design == "vfa" else [])
    bv = H.bench(design, dev, "VIN in 0 DC 0\n", RS, cl, over, inject="v") + ns
    bi = H.bench(design, dev, "VIN in 0 DC 0\n", RS, cl, over, inject="i") + ns
    H.run(ng, H.write(folder, H.deck("loop v", dev, bv, sweep + "wrdata tv.txt " + " ".join(vecs)), "tv.cir"))
    H.run(ng, H.write(folder, H.deck("loop i", dev, bi, sweep + "wrdata ti.txt i(vinj) i(vm2)"), "ti.cir"))
    dv, di = H.cols(folder / "tv.txt"), H.cols(folder / "ti.txt")
    f = dv[:, 0]
    v = {n: dv[:, 1 + 2 * k] + 1j * dv[:, 2 + 2 * k] for k, n in enumerate(vecs)}
    tv = -v["v(outi)"] / v["v(fbn)"]
    i1, i2 = -(di[:, 1] + 1j * di[:, 2]), di[:, 3] + 1j * di[:, 4]
    ti = -i1 / i2
    t = (tv * ti - 1) / (tv + ti + 2)
    mag, pt = np.abs(t), ph(t)
    k = int(np.nonzero(mag < 1)[0][0])
    fc = float(f[k])
    pm = 180 + float(pt[k])
    beta = v["v(inn)"] / v["v(fbn)"]
    hfe = v["v(x1.bp)"] / (-v["v(inn)"])
    aos = v["v(outi)"] / v["v(x1.bp)"]
    lag_beta = -ph(beta)
    lag_fe = -(ph(hfe) + 90.0)
    lag_os = -ph(aos)
    out = dict(cl_pF=cl * 1e12, f_c_MHz=fc / 1e6, pm_deg=pm, t_dc_dB=float(20 * math.log10(mag[0])),
               pm_from_blocks=90 - at(f, lag_fe, fc) - at(f, lag_os, fc) - at(f, lag_beta, fc),
               lag_beta=at(f, lag_beta, fc), lag_fe=at(f, lag_fe, fc), lag_os=at(f, lag_os, fc),
               beta_dc=float(abs(beta[0])), hfe_dc=float(abs(hfe[0])), aos_dc=float(abs(aos[0])),
               aos_mag_fc=at(f, np.abs(aos), fc))
    php = ph(hfe)
    kd = int(np.nonzero(php <= php[0] - 45)[0][0])
    out["f_dominant_Hz"] = float(f[kd])
    if "v(x1.a1)" in v:
        hin = v["v(x1.a1)"] / (-v["v(inn)"])
        hvas = v["v(x1.bp)"] / v["v(x1.a1)"]
        out["lag_in"] = at(f, -ph(-hin), fc)
        out["lag_vas"] = at(f, -(ph(-hvas) + 90.0), fc)
        out["hin_dc"] = float(abs(hin[0]))
    for key in ("lag_beta", "lag_fe", "lag_os", "lag_in", "lag_vas"):
        if key in out and out[key] > 0.05:
            out["f_eq_" + key[4:] + "_MHz"] = fc / math.tan(math.radians(out[key])) / 1e6
    curves = dict(f=f.tolist(), lag_beta=lag_beta.tolist(), lag_fe=lag_fe.tolist(), lag_os=lag_os.tolist(),
                  mag_t=mag.tolist(), ph_t=pt.tolist())
    if "v(x1.a1)" in v:
        curves["lag_in"] = (-ph(-hin)).tolist()
        curves["lag_vas"] = (-(ph(-hvas) + 90.0)).tolist()
    return out, curves


def main():
    models.prepare()
    ng = NgSpice()
    res, curves = {}, {}
    for tag, design, over, cls in DESIGNS:
        for cl in cls:
            o, c = run_case(ng, tag, design, over, cl)
            res[f"{tag}_{cl*1e12:g}pF"] = o
            curves[f"{tag}_{cl*1e12:g}pF"] = c
            extra = (f", input stage {o['lag_in']:.1f} + VAS/node {o['lag_vas']:.1f}" if "lag_in" in o else "")
            print(f"design {tag}, {cl*1e12:g} pF: crossover {o['f_c_MHz']:.2f} MHz, PM {o['pm_deg']:.1f} deg "
                  f"(blocks give {o['pm_from_blocks']:.1f}); lag at crossover: feedback {o['lag_beta']:.1f}, "
                  f"front end {o['lag_fe']:.1f}{extra}, output stage {o['lag_os']:.1f} deg; "
                  f"|A_os| {o['aos_mag_fc']:.3f} at f_c", flush=True)
            print("      dominant pole %.3g Hz; DC: beta %.4f, front end %.4g, output stage %.4f, T %.1f dB; "
                  "equivalent poles (MHz): %s" % (o["f_dominant_Hz"], o["beta_dc"], o["hfe_dc"], o["aos_dc"], o["t_dc_dB"],
                  ", ".join(f"{k[5:-4]} {o[k]:.0f}" for k in o if k.startswith("f_eq_"))), flush=True)
    with open(H.RESULTS / "pole_budget.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dict(summary=res, curves=curves), fh)


if __name__ == "__main__":
    main()
