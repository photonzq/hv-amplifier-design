"""Rising edge of the +-100 V step into the design load, with the current limiter probed: the
collector current of the NPN-side limiter transistor QL1, the current in the NPN output
transistor's emitter (source) resistor, and the output current through RS.  The single
amplifiers run into 300 pF as in Tables 5, 8, 13 and 26; 'A1x4' is the four design-A1 modules
of Section 5.8 into 1 nF, with module 1 probed.  Designs A, B, C1 and C2 also run once more
with the limiter removed (ilim=0), so that the limiter's part in the shape of the edge
(Section 5.11) can be read directly.  The bridges have their own probe (bridge_step_probe.py).
One short transient per case (a few seconds each).

Usage: python step_limiter_probe.py [A A2 B C1 C2 A_mos C2_mos A1x4 ...]
"""
import sys

import numpy as np

import hvamp_sim as H
import models
import parallel_sim as P
from ngspice_shared import NgSpice

RS = 47.0
AMP = 2.5
MOS = dict(rd=430, rgate=22, ro=0.82)
# name: (design, output devices, parameters, run once more without the limiter)
CASES = {
    "A": ("vfa", "mje15034", dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1), True),
    "A2": ("vfa", "mje15034", dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1, hvn="FZT458", hvp="FZT558",
                                   n_drv=2, rd=100, rb1="2752"), False),
    "B": ("cfa", "mje15034", dict(ri=135, rx=3.3, rb1="2.827k", ilim=1, rf=1500, rg=38.46), True),
    "C1": ("opc1", "mje15034", dict(), True),
    "C2": ("opc2", "mje15034", dict(), True),
    "A_mos": ("vfa", "fqp3p50_fdp5n50nz", dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1, rb1="12663", **MOS), False),
    "C2_mos": ("opc2", "fqp3p50_fdp5n50nz", dict(rb1="12678", **MOS), False),
}
VECS = ["v(out)", "v(outi)", "v(x1.o1)", "@q.x1.ql1[ic]"]


def report(name, t, vo, i_out, i_e1, iql, limiter, errs):
    slope = np.gradient(vo, t * 1e-9) / 1e6
    k = int(np.argmax(i_out))
    print(f"##### {name}: peak output current {i_out[k]:.3f} A at {t[k]:.1f} ns (output {vo[k]:.1f} V); "
          f"steepest slope {slope.max():.0f} V/us", errs or "")
    if limiter:
        on = np.nonzero(iql > 1e-3)[0]
        j = int(np.argmax(iql))
        if on.size:
            print(f"   limiter QL1 above 1 mA from {t[on[0]]:.1f} ns to {t[on[-1]]:.1f} ns; peak {iql[j]*1e3:.1f} mA "
                  f"at {t[j]:.1f} ns, output current then {i_out[j]:.3f} A")
        else:
            print(f"   limiter QL1 never above 1 mA (peak {iql[j]*1e3:.2f} mA at {t[j]:.1f} ns)")
    print("   t (ns)  v_out (V)  slope (V/us)  i_out (A)  i_RO1 (A)  i_QL1 (mA)")
    for tq in range(10, 135, 5):
        j = int(np.argmin(np.abs(t - tq)))
        print(f"   {t[j]:6.1f}  {vo[j]:8.1f}  {slope[j]:11.0f}  {i_out[j]:9.3f}  {i_e1[j]:9.3f}  {iql[j]*1e3:9.2f}")


def probe(ng, name, design, out_dev, over):
    limiter = bool(over.get("ilim", 1))
    vecs = VECS if limiter else VECS[:-1]
    body = (H.bench(design, out_dev, f"VIN in 0 DC 0 PULSE(-{AMP:g} {AMP:g} 200n 1n 1n 1.8u 4u)\n", RS, 300e-12, over)
            + H.op_nodeset(ng, design, out_dev, over, RS, vin0=-AMP))
    folder = H.RUNS / "step_probe" / name
    ctl = "save " + " ".join(vecs) + "\ntran 0.2n 1.2u 0 0.2n\nwrdata probe.txt " + " ".join(vecs)
    errs = H.run(ng, H.write(folder, H.deck(f"step probe {name}", out_dev, body, ctl), "probe.cir"))
    d = H.cols(folder / "probe.txt")
    col = {v: d[:, 1 + k] for k, v in enumerate(vecs)}
    vo, voi = col["v(out)"], col["v(outi)"]
    ro = float(over.get("ro", 1.0))
    iql = col["@q.x1.ql1[ic]"] if limiter else np.zeros_like(vo)
    report(name, d[:, 0] * 1e9 - 200.0, vo, (voi - vo) / RS, (col["v(x1.o1)"] - voi) / ro, iql, limiter, errs)


def probe_modules(ng):
    overs = P.CASES["A1x4"]
    body, _ = P.bench_par(overs, f"VIN in 0 DC 0 PULSE(-{AMP:g} {AMP:g} 200n 1n 1n 1.8u 4u)\n", 1e-9)
    body += P.nodeset(ng, "A1x4", overs, -AMP)
    vecs = ["v(out)", "v(outi1)", "v(x1.o1)", "@q.x1.ql1[ic]"]
    folder = H.RUNS / "step_probe" / "A1x4"
    ctl = "save " + " ".join(vecs) + "\ntran 0.2n 1.2u 0 0.2n\nwrdata probe.txt " + " ".join(vecs)
    errs = H.run(ng, H.write(folder, H.deck("step probe A1x4", P.DEV, body, ctl), "probe.cir"))
    d = H.cols(folder / "probe.txt")
    col = {v: d[:, 1 + k] for k, v in enumerate(vecs)}
    vo, voi = col["v(out)"], col["v(outi1)"]
    report("A1x4 (module 1, 1 nF)", d[:, 0] * 1e9 - 200.0, vo, (voi - vo) / P.RS, (col["v(x1.o1)"] - voi) / 1.0,
           col["@q.x1.ql1[ic]"], True, errs)


def main():
    models.prepare()
    ng = NgSpice()
    for name in sys.argv[1:] or [*CASES, "A1x4"]:
        if name == "A1x4":
            probe_modules(ng)
            continue
        design, out_dev, over, nolim = CASES[name]
        probe(ng, name, design, out_dev, over)
        if nolim:
            probe(ng, name + "_nolim", design, out_dev, dict(over, ilim=0))


if __name__ == "__main__":
    main()
