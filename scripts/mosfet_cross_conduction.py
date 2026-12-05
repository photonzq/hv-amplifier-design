"""Why the MOSFET output stage cross-conducts at 2 MHz into 300 pF (Section 6.2 of the note).

Re-runs design A's full-power 2 MHz sine into 300 pF (as check_sine does) with the output stage's
internal nodes saved, and prints, at the instants of the largest load current in each direction,
both output devices' currents, their gate-source voltages, the currents in the gate stoppers and the
drop across them, and the drivers' emitter voltages.  The gate-stopper current of the device that
should be off is its gate-drain (Miller) current, C_gd dv/dt; its drop across the stopper and the
gate resistance inside the model raises that device's gate-source voltage.

Usage: python mosfet_cross_conduction.py [fdp|fqp|bjt ...] [key=value ...]    (seconds per case)
"""
import sys

import numpy as np

import hvamp_sim as H
import models
import mosfet_output_stage as M
from ngspice_shared import NgSpice

F0 = 2e6


def run(ng, pkey, extra=None, label=""):
    design, dev, over = M.setup("A", pkey, extra)
    p = H.amp_text(design, dev, over)[1]
    gates = ("x1.g1", "x1.g2") if p.get("rgate") else ("x1.d1", "x1.d2")
    vecs = ["v(out)", "v(outi)", "v(x1.o1)", "v(x1.o2)", f"v({gates[0]})", f"v({gates[1]})", "v(x1.d1)", "v(x1.d2)",
            "v(x1.bp)", "v(x1.bn)"]
    mos = bool(p.get("rgate"))
    if mos:
        # the channel currents of the BSIM3 cores (drain current, without the capacitances' currents)
        vecs += ["@m.x1.xq15.m_bsim3[id]", "@m.x1.xq16.m_bsim3[id]"]
    folder = H.RUNS / "mosfet_cross_conduction" / f"A_{pkey}{label}"
    body = H.bench(design, dev, f"VIN in 0 DC 0 SIN(0 2.5 {F0:g})\n", M.RS, 300e-12, over) + \
        H.op_nodeset(ng, design, dev, over, M.RS) + H.INTERP
    errs = H.run(ng, H.write(folder, H.deck("cross conduction", dev, body,
                                            "save " + " ".join(vecs) + "\n" + H.sine_tran(F0)[1] +
                                            "wrdata x.txt " + " ".join(vecs)), "x.cir"))
    d = H.cols(folder / "x.txt")
    t = d[:, 0]
    tu = np.linspace(t[-1] - 1 / F0, t[-1], 4000, endpoint=False)
    v = {name: np.interp(tu, t, d[:, 1 + k]) for k, name in enumerate(vecs)}
    i_n = v["v(x1.o1)"] - v["v(outi)"]
    i_p = v["v(outi)"] - v["v(x1.o2)"]
    i_load = (v["v(outi)"] - v["v(out)"]) / M.RS
    rg = float(p.get("rgate", 0) or 0)
    i_g1 = (v["v(x1.d1)"] - v[f"v({gates[0]})"]) / rg if rg else np.zeros_like(tu)
    i_g2 = (v["v(x1.d2)"] - v[f"v({gates[1]})"]) / rg if rg else np.zeros_like(tu)
    dvdt = np.gradient(v["v(outi)"], tu)
    print(f"design A, pair {pkey}{label}: P(N/P) {np.mean((120 - v['v(x1.o1)']) * i_n):.1f}/"
          f"{np.mean((v['v(x1.o2)'] + 120) * i_p):.1f} W", errs or "")
    if mos:
        ch_n = np.abs(v["@m.x1.xq15.m_bsim3[id]"])
        ch_p = np.abs(v["@m.x1.xq16.m_bsim3[id]"])
        rail = 120.0
        # dissipation of each device: its channel current times its drain-source voltage (the
        # capacitances' currents store and return energy and dissipate nothing inside the device)
        print(f"   channel-only dissipation N/P {np.mean((rail - v['v(x1.o1)']) * ch_n):.1f}/"
              f"{np.mean((v['v(x1.o2)'] + rail) * ch_p):.1f} W")
    for name, k in (("rising", int(np.argmax(i_load))), ("falling", int(np.argmin(i_load)))):
        if mos:
            print(f"   {name} edge: channel currents N {ch_n[k] * 1e3:5.0f} mA, P {ch_p[k] * 1e3:5.0f} mA")
        print(f"   {name} edge (v(outi) {v['v(outi)'][k]:6.1f} V, {dvdt[k] / 1e6:6.0f} V/us, load {i_load[k] * 1e3:5.0f} mA): "
              f"I_N {i_n[k] * 1e3:5.0f} mA, I_P {i_p[k] * 1e3:5.0f} mA; V_GS(N) {v[f'v({gates[0]})'][k] - v['v(x1.o1)'][k]:.2f} V, "
              f"V_SG(P) {v['v(x1.o2)'][k] - v[f'v({gates[1]})'][k]:.2f} V; gate-stopper currents {i_g1[k] * 1e3:5.1f} / "
              f"{i_g2[k] * 1e3:5.1f} mA (drops {i_g1[k] * rg:.2f} / {i_g2[k] * rg:.2f} V); "
              f"V(d1) - V(d2) {v['v(x1.d1)'][k] - v['v(x1.d2)'][k]:.2f} V, V_BB {v['v(x1.bp)'][k] - v['v(x1.bn)'][k]:.2f} V")
    return dict(i_n=i_n, i_p=i_p)


def main():
    args = sys.argv[1:]
    pairs = [a for a in args if "=" not in a] or ["bjt", "fdp", "fqp"]
    extra = {}
    for a in args:
        if "=" in a:
            k, val = a.split("=", 1)
            extra[k] = float(val) if val.replace(".", "", 1).isdigit() else val
    label = "".join(f"_{k}{v}" for k, v in extra.items())
    models.prepare()
    ng = NgSpice()
    for pkey in pairs:
        run(ng, pkey, extra or None, label)


if __name__ == "__main__":
    main()
