"""Rising edge of the +-100 V differential step into 1 nF for the bridge cases of bridge_sim.py, with
the current limiter of module a1 probed: the collector currents of its limiter transistors QL1/QL2,
the current in each output transistor's 1 ohm emitter resistor, the module output current, and the
two VAS nodes.  One short transient per case (about 3 s each).

Usage: python bridge_step_probe.py [B2 B4]"""
import sys

import numpy as np

import bridge_sim as B
import hvamp_sim as H
import models
from ngspice_shared import NgSpice

RB1 = "2792"          # spreader resistor found by bridge_sim.pick_rb1 at +-65 V (50 mA idle)


def probe(ng, case):
    n, rs = B.CASES[case]["n"], B.CASES[case]["rs"]
    over = dict(B.A1, rb1=RB1)
    body, _ = B.bench(over, n, rs, f"VIN in 0 DC 0 PULSE(-{B.AMP:g} {B.AMP:g} 200n 1n 1n 1.8u 4u)\n", 1e-9)
    vecs = ["v(outa)", "v(outb)", "v(outia1)", "v(xa1.o1)", "v(xa1.o2)", "v(xa1.bp)", "v(xa1.bn)",
            "@q.xa1.ql1[ic]", "@q.xa1.ql2[ic]"]
    folder = H.RUNS / "bridge" / case / "step_probe"
    ctl = "save " + " ".join(vecs) + "\ntran 0.2n 1.2u 0 0.2n\nwrdata probe.txt " + " ".join(vecs)
    errs = H.run(ng, H.write(folder, H.deck("bridge step probe", B.DEV, body + B.nodeset(ng, case, over, n, rs, -B.AMP), ctl),
                             "probe.cir"))
    d = H.cols(folder / "probe.txt")
    t = d[:, 0] * 1e9
    col = {v: d[:, 1 + k] for k, v in enumerate(vecs)}
    va, vb, voi = col["v(outa)"], col["v(outb)"], col["v(outia1)"]
    vd = va - vb
    i_mod = (voi - va) / rs
    i_e1 = (col["v(xa1.o1)"] - voi) / 1.0
    iql1 = col["@q.xa1.ql1[ic]"]
    slope = np.gradient(vd, t * 1e-9) / 1e6
    print(f"##### {case}: {n} modules per side, RS {rs:g} ohm", errs or "")
    on = np.nonzero(iql1 > 1e-3)[0]
    if on.size:
        print(f"limiter QL1 above 1 mA from {t[on[0]]:.1f} ns to {t[on[-1]]:.1f} ns; peak {iql1.max()*1e3:.1f} mA at "
              f"{t[int(np.argmax(iql1))]:.1f} ns; module current then {i_mod[int(np.argmax(iql1))]:.3f} A")
    else:
        print(f"limiter QL1 never above 1 mA (peak {iql1.max()*1e3:.3f} mA)")
    print("   t (ns)  v_load (V)  slope (V/us)  i_module (A)  i_RO1 (A)  i_QL1 (mA)  v_bp (V)  v_outi (V)")
    for tq in (210, 220, 225, 230, 235, 240, 245, 250, 255, 260, 270, 280, 290, 300, 320, 340, 360, 380, 400):
        j = int(np.argmin(np.abs(t - tq)))
        print(f"   {t[j]:6.1f}  {vd[j]:9.1f}  {slope[j]:11.0f}  {i_mod[j]:11.3f}  {i_e1[j]:9.3f}  {iql1[j]*1e3:9.2f}"
              f"  {col['v(xa1.bp)'][j]:8.1f}  {voi[j]:9.1f}")


def main():
    H.RAILS.clear()
    H.RAILS.update(B.RAILS_BRIDGE)
    models.prepare()
    ng = NgSpice()
    for case in sys.argv[1:] or ["B2", "B4"]:
        probe(ng, case)


if __name__ == "__main__":
    main()
