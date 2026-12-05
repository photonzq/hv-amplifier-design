"""Where the third harmonic at 2 MHz comes from (Section 5.10): designs C1 and C2 with parts of
their path to the high-impedance node replaced by ideal elements, all at full power (2 MHz,
+-100 V input range) into 300 pF.  The options are those of hvamp_sim.py (opc1 'path', opc2
'cascode') and are for diagnosis only.

C1 (the op amp's supply currents reach the node through level shifters, mirrors and cascodes):
  real            the circuit as designed
  ideal_mirror    exact current copiers in place of the high-voltage mirrors
  ideal_shift     no level shifters and no mirrors
  ideal_all       no cascodes either; their collector-base capacitance kept as fixed capacitors
  ideal_all_nlc   as ideal_all, but that capacitance keeps its voltage dependence (junctions
                  with the cascodes' CJC, VJC and MJC)
  split_A/B       the op amp's output current split between the real cascodes in class A or in
                  class B, same 12 mA idle current (RB1 re-trimmed for it)
  output_sense    the op amp's output current copied onto the node, cascodes as fixed capacitors
  output_ideal    the same with an idealised op amp
C2 (the op amp drives design A's input cascodes, collector resistors and VAS):
  real            the circuit as designed
  linear_vas      collector and VAS emitter resistors 316 and 113 ohm (same transconductance)
  linear_vas_ideal_op   the same with an idealised op amp
  csc_linear      VAS cascodes replaced by an exact transfer plus fixed capacitors
  csc_junction    exact transfer plus voltage-dependent junction capacitors
Design A's saved run is the reference.  Printed: THD, harmonics 2, 3 and 5, amplitude.  Results go
to ../sim/results/distortion_trace.json.  About a minute in all (one operating point and one 5 us
transient per case; the split cases also re-trim RB1).  Cases named on the command line, as
design:case, are run alone and merged into the saved results.

Usage: python distortion_trace.py [C2:linear_vas_ideal_op ...]
"""
import json
import sys

import numpy as np

import hvamp_sim as H
import models
import opamp_front_end as O
from ngspice_shared import NgSpice

OUT, RS = "mje15034", 47.0
C1 = [("real", {}), ("ideal_mirror", dict(path="ideal_mirror")), ("ideal_shift", dict(path="ideal_shift")),
      ("ideal_all", dict(path="ideal_all")), ("ideal_all_nlc", dict(path="ideal_all_nlc")),
      ("split_A", dict(path="split_A")), ("split_B", dict(path="split_B")),
      ("output_sense", dict(path="output_sense")), ("output_ideal", dict(path="output_sense", opamp="OPID"))]
C2 = [("real", {}), ("linear_vas", dict(rc=316, rev=113, rp=1130, vce=6, vcv=10)),
      ("linear_vas_ideal_op", dict(rc=316, rev=113, rp=1130, vce=6, vcv=10, opamp="OPID")),
      ("csc_linear", dict(cascode="linear")), ("csc_junction", dict(cascode="junction"))]
REF_A = "vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.742k_ilim1.0_mje15034"


def harmonics(path, f0=2e6):
    d = np.loadtxt(path, skiprows=1)
    t = d[:, 0]
    t_end = H.sine_tran(f0)[0]
    tu = np.linspace(t_end - 4 / f0, t_end, 4096, endpoint=False)
    vo = np.interp(tu, t, d[:, 1])
    spec = np.abs(np.fft.rfft(vo)) * 2 / len(tu)
    a1 = spec[4]
    thd = np.sqrt(sum(spec[4 * k] ** 2 for k in range(2, 11))) / a1
    return dict(amp=float(a1), thd_pct=float(thd * 100),
                **{f"h{k}_dBc": float(20 * np.log10(spec[4 * k] / a1)) for k in (2, 3, 5)})


def case(ng, design, name, over):
    tag = f"_trace_{name}"
    op = H.check_op(ng, design, OUT, over=over, tag=tag)
    H.check_sine(ng, design, OUT, over=over, tag=tag, rs=RS, cls=(300e-12,), f0=2e6)
    h = harmonics(H.RUNS / "sine" / f"{design}{tag}_{OUT}" / "cl300p_2MHz" / "sine.txt")
    return dict(iq_out_mA=op["i_out_quiescent"] * 1e3, **h)


def main(only=()):
    models.prepare()
    ng = NgSpice()
    saved = H.RESULTS / "distortion_trace.json"
    res = {"C1": {}, "C2": {}}
    if only and saved.exists():
        with open(saved, encoding="utf-8") as fh:
            res = json.load(fh)

    def wanted(design, name):
        return not only or f"{design}:{name}" in only
    if any(wanted("C1", n) for n, _ in C1 if n.startswith("split")):
        rb_split = O.tune_rb1(ng, "opc1", dict(path="split_A"))
    for name, over in C1:
        if not wanted("C1", name):
            continue
        if name.startswith("split"):
            over = dict(over, rb1=rb_split)
        res["C1"][name] = case(ng, "opc1", name, over)
    for name, over in C2:
        if wanted("C2", name):
            res["C2"][name] = case(ng, "opc2", name, over)
    res["A"] = {"real": harmonics(H.RUNS / "sine" / REF_A / "cl300p_2MHz" / "sine.txt")}
    print("\ncase                    THD      H2      H3      H5   (dBc; 2 MHz, 300 pF)   idle")
    for d in ("C1", "C2", "A"):
        for name, r in res[d].items():
            idle = f"{r['iq_out_mA']:.1f} mA" if "iq_out_mA" in r else ""
            print(f"{d} {name:18s} {r['thd_pct']:6.3f} %  {r['h2_dBc']:6.1f}  {r['h3_dBc']:6.1f}  {r['h5_dBc']:6.1f}   {idle}")
    with open(H.RESULTS / "distortion_trace.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh)


if __name__ == "__main__":
    main(tuple(sys.argv[1:]))
