"""Where design C1's distortion comes from: the same full-power 2 MHz sine into 300 pF, with
the parts of C1's path from the op amp to the node replaced by ideal elements one step at a time
(hvamp_sim.py, option 'path' of design opc1), and with an idealised op amp in the last step.

  real          the circuit as designed
  ideal_mirror  exact current copiers in place of the high-voltage mirrors
  ideal_shift   no level shifters and no mirrors: the op amp's supply currents are copied
                exactly onto the cascodes' emitters
  ideal_all     no cascodes either: the supply currents are copied onto bp and bn, the
                cascodes' collector-base capacitance kept as fixed capacitors
  output_sense  the op amp's output current (sensed in series with its output) is copied onto
                the node, with the THS3001 ...
  output_ideal  ... and with an idealised first-order op amp (1.2 GHz) in its place

For each step the script prints the output idle current, the loop's crossover and phase margin
without load and with 300 pF, and the amplitude, THD and harmonics 2, 3 and 5 of the output; the
reference designs A and C2 are read from their saved runs.  Results go to
../sim/results/c1_distortion_trace.json.  Each step runs one operating point, two loop sweeps
and one 5 us transient (a few seconds).

Usage: python c1_distortion_trace.py
"""
import json

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

OUT, RS = "mje15034", 47.0
STEPS = [("real", {}), ("ideal_mirror", dict(path="ideal_mirror")), ("ideal_shift", dict(path="ideal_shift")),
         ("ideal_all", dict(path="ideal_all")), ("output_sense", dict(path="output_sense")),
         ("output_ideal", dict(path="output_sense", opamp="OPID"))]
REFS = {"design A": "vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.72k_ilim1.0_mje15034", "design C2": "opc2_mje15034"}


def harmonics(path, f0=2e6):
    d = np.loadtxt(path, skiprows=1)
    t = d[:, 0]
    t_end = 10 / f0
    tu = np.linspace(t_end - 4 / f0, t_end, 4096, endpoint=False)
    vo = np.interp(tu, t, d[:, 1])
    spec = np.abs(np.fft.rfft(vo)) * 2 / len(tu)
    a1 = spec[4]
    thd = np.sqrt(sum(spec[4 * k] ** 2 for k in range(2, 11))) / a1
    return dict(amp=float(a1), thd_pct=float(thd * 100),
                **{f"h{k}_dBc": float(20 * np.log10(spec[4 * k] / a1)) for k in (2, 3, 5)})


def main():
    models.prepare()
    ng = NgSpice()
    res = {}
    for name, over in STEPS:
        op = H.check_op(ng, "opc1", OUT, over=over, tag=f"_{name}")
        loop = H.check_loop(ng, "opc1", OUT, over=over, tag=f"_{name}", rs=RS, cls=(0, 300e-12))
        H.check_sine(ng, "opc1", OUT, over=over, tag=f"_{name}", rs=RS, cls=(300e-12,), f0=2e6)
        h = harmonics(H.RUNS / "sine" / f"opc1_{name}_{OUT}" / "cl300p_2MHz" / "sine.txt")
        res[name] = dict(iq_out_mA=op["i_out_quiescent"] * 1e3, loop=loop, **h)
    for name, folder in REFS.items():
        res[name] = harmonics(H.RUNS / "sine" / folder / "cl300p_2MHz" / "sine.txt")
    print("\nstep              THD     H2      H3      H5    (dBc; 2 MHz, 300 pF)   PM 0 pF / 300 pF")
    for name, r in res.items():
        pm = (f"{r['loop']['0pF']['pm_deg']:.1f} / {r['loop']['300pF']['pm_deg']:.1f} deg" if "loop" in r else "")
        print(f"{name:15s} {r['thd_pct']:6.3f} %  {r['h2_dBc']:6.1f}  {r['h3_dBc']:6.1f}  {r['h5_dBc']:6.1f}   {pm}")
    with open(H.RESULTS / "c1_distortion_trace.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, default=str)


if __name__ == "__main__":
    main()
