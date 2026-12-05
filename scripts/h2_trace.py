"""Where design A's second harmonic at 2 MHz comes from, and why it grows with the load
(Section 5.12 of the note).

A complementary stage with ideal mirror-image halves makes no even harmonics: each half-cycle
is the negative of the other.  The script therefore makes design A symmetric step by step, by
replacing PNP transistors with the exact mirror image of their NPN partner (a PNP with the
NPN's own model card, models.MIRRORED), and measures what is left:

  real      design A as in Table 5
  sym_out   the PNP output transistor MJE15035 replaced by MJE15034M
  sym_drv   also the PNP driver KSA1381 replaced by KSC3503M
  sym_all   also every other PNP of the signal path: the input cascodes and the VAS cascode
            (KSC3503M), the PNP input pair, its tail transistor and the VAS transistor
            (2N3904M), and the PNP-side limiter (2N3904M)

Which difference between the two output cards makes the load-dependent part is found from
sym_out by giving its mirrored PNP one group of the MJE15035's parameters at a time
(cases swap_<group>; the groups are in GROUPS):

  swap_ikf   IKF, the knee of high-level injection (0.16 A in the MJE15034, 0.90 A in the MJE15035)
  swap_dc    the rest of the DC law: IS, NF, BF, ISE, NE
  swap_vaf   the forward Early voltage VAF
  swap_tf    the transit time and its bias dependence: TF, XTF, VTF, ITF
  swap_cjc   the collector-base junction: CJC, VJC, MJC, XCJC
  swap_cje   the emitter-base junction: CJE, VJE, MJE
  swap_rb    the resistances: RB, RBM, IRB, RE, RC

In every case the clamp's upper resistor RCA is set for 5.0 mA of clamp current and RB1 for
50 mA of output idle current, as in the design (nested bisection on the operating point).
Then full-power 2 MHz sines (+-100 V input range, 45 us of settling) run into 0 to 400 pF
behind 47 ohm.  Printed for each: amplitude, THD, the second, third and fifth harmonics in
dBc, and the second harmonic's phase against the fundamental, arg(X2) - 2 arg(X1), over the
last four periods.  Results go to ../sim/results/h2_trace.json.

Usage: python h2_trace.py [case ...]      (default: all cases)
       python h2_trace.py amplitudes [case ...]   (real, sym_out and swap_rb by default, at 10 V and
                                                  50 V of output amplitude)
"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

RS = 47.0
F0 = 2e6
A = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1)
CASES = {
    "real": ("mje15034", dict(A)),
    "sym_out": ("mje15034_sym", dict(A)),
    "sym_drv": ("mje15034_sym", dict(A, drvn="KSC3503", drvp="KSC3503M")),
    "sym_all": ("mje15034_sym", dict(A, drvn="KSC3503", drvp="KSC3503M", hvp="KSC3503M", vcp="KSC3503M",
                                     lvp="2N3904M", qlp="2N3904M")),
}
LOADS = (0, 100e-12, 200e-12, 300e-12, 400e-12)
OUT = H.RESULTS / "h2_trace.json"

# parameter groups of the output cards, for the swap cases
GROUPS = {
    "ikf": ("IKF",),
    "dc": ("IS", "NF", "BF", "ISE", "NE"),
    "vaf": ("VAF",),
    "tf": ("TF", "XTF", "VTF", "ITF"),
    "cjc": ("CJC", "VJC", "MJC", "XCJC"),
    "cje": ("CJE", "VJE", "MJE"),
    "rb": ("RB", "RBM", "IRB", "RE", "RC"),
}


def card(fname):
    """Parameters of an onsemi .MODEL card as a dict with upper-case keys."""
    text = (H.ROOT / "sim" / "models" / "onsemi" / fname).read_text(encoding="latin-1")
    body = text[text.upper().index(".MODEL"):]
    return {k.upper(): v for k, v in re.findall(r"([A-Za-z]+)\s*=\s*([-+0-9.eE]+)", body)}


def hybrid(group):
    """A PNP with the MJE15034's card in which one group of parameters is the MJE15035's,
    registered as an output-device pair with the real MJE15034 as the NPN."""
    params = card("MJE15034_onsemi.lib")
    pnp = card("MJE15035_onsemi.lib")
    for k in GROUPS[group]:
        params[k] = pnp.get(k, params.get(k))
    name = f"HYB_{group.upper()}"
    model = " ".join(f"{k}={v}" for k, v in params.items())
    H.OUTPUT_DEVICES[f"hyb_{group}"] = dict(text=f"\n.subckt {name} c b e\nQ1 c b e {name}_M\n"
                                                 f".model {name}_M PNP({model})\n.ends\n",
                                            n="MJE15034", p=name)
    return f"hyb_{group}"


for _g in GROUPS:
    CASES[f"swap_{_g}"] = (hybrid(_g), dict(A))


def op(ng, dev, over, tag):
    body = H.bench("vfa", dev, "VIN in 0 DC 0\n", RS, 0, over)
    folder = H.RUNS / "h2_trace" / f"op_{tag}"
    names = ["(v(x1.o1)-v(outi))/1", "v(x1.d1)", "v(x1.d2)", "@q.x1.qc[ic]",
             "@q.x1.xq13.q1[ic]", "@q.x1.xq14.q1[ic]"]
    H.run(ng, H.write(folder, H.deck("op", dev, body, "op\nprint " + " ".join(names) + "\n"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    return dict(iq=val(names[0]), v_link=val("v(x1.d1)") - val("v(x1.d2)"), i_clamp=val(names[3]),
                i_drv13=val(names[4]), i_drv14=abs(val(names[5])))


def tune_rb1(ng, dev, over, tag):
    lo, hi = 2300.0, 3100.0
    for _ in range(13):
        mid = 0.5 * (lo + hi)
        if op(ng, dev, dict(over, rb1=f"{mid:.2f}"), tag)["iq"] < 0.050:
            lo = mid
        else:
            hi = mid
    rb1 = round(0.5 * (lo + hi), 1)
    assert 2310 < rb1 < 3090, rb1
    return rb1


def tune(ng, name):
    dev, over = CASES[name]
    lo, hi = 500.0, 1000.0
    for _ in range(10):
        mid = 0.5 * (lo + hi)
        o = dict(over, clamp_ra=f"{mid:.1f}")
        o["rb1"] = f"{tune_rb1(ng, dev, o, name):g}"
        if op(ng, dev, o, name)["i_clamp"] > 5e-3:
            lo = mid
        else:
            hi = mid
    over = dict(over, clamp_ra=f"{round(0.5 * (lo + hi), 1):g}")
    over["rb1"] = f"{tune_rb1(ng, dev, over, name):g}"
    v = op(ng, dev, over, name)
    print(f"{name}: RCA {over['clamp_ra']} ohm, RB1 {over['rb1']} ohm; idle {v['iq']*1e3:.2f} mA, clamp "
          f"{v['i_clamp']*1e3:.2f} mA, link {v['v_link']:.4f} V, drivers {v['i_drv13']*1e3:.1f}/"
          f"{v['i_drv14']*1e3:.1f} mA", flush=True)
    return dev, over, v


def harmonics(path):
    """X1, X2, X3, X5 over the last four periods (4096 points, as hvamp_sim.check_sine)."""
    d = H.cols(path)
    t_end = H.sine_tran(F0)[0]
    tu = np.linspace(t_end - 4 / F0, t_end, 4096, endpoint=False)
    vo = np.interp(tu, d[:, 0], d[:, 1])
    x = np.fft.rfft(vo) * 2 / len(tu)
    x1 = x[4]
    out = {f"h{k}_dBc": float(20 * math.log10(abs(x[4 * k]) / abs(x1))) for k in (2, 3, 5)}
    ph2 = math.degrees(np.angle(x[8]) - 2 * np.angle(x1))
    out["h2_phase_deg"] = float((ph2 + 180) % 360 - 180)
    out["amp_V"] = float(abs(x1))
    return out


def amplitudes(ng, res, names=("real", "sym_out", "swap_rb")):
    """The same comparison at smaller amplitudes: design A, the mirrored output pair and the
    mirrored pair with the MJE15035's resistances at 10 V and 50 V (0.25 V and 1.25 V at the
    input), without load and into 300 pF."""
    out = res.setdefault("amplitudes", {})
    for name in names:
        dev, over, _ = tune(ng, name)
        for amp in (0.25, 1.25):
            tag = f"_h2_{name}_a{amp:g}"
            sine = H.check_sine(ng, "vfa", dev, over=over, tag=tag, rs=RS, cls=(0, 300e-12), f0=F0, amp=amp)
            for cl in (0, 300e-12):
                key = f"{cl*1e12:g}pF"
                h = harmonics(H.RUNS / "sine" / f"vfa{tag}_{dev}" / f"cl{cl*1e12:g}p_2MHz" / "sine.txt")
                out.setdefault(name, {}).setdefault(f"{amp * 40:g}V", {})[key] = dict(sine[key], **h)
                print(f"{name:8s} {amp*40:4.0f} V {key:>6s}: H2 {h['h2_dBc']:6.1f} dBc, H3 {h['h3_dBc']:6.1f} dBc, "
                      f"THD {sine[key]['thd_pct']:.3f} %", flush=True)
            OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")


def main():
    if sys.argv[1:2] == ["amplitudes"]:
        models.prepare()
        ng = NgSpice()
        res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        amplitudes(ng, res, *([tuple(sys.argv[2:])] if sys.argv[2:] else []))
        return
    names = sys.argv[1:] or list(CASES)
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for name in names:
        dev, over, v = tune(ng, name)
        tag = f"_h2_{name}"
        loads = (0, 300e-12) if name.startswith("swap_") else LOADS
        sine = H.check_sine(ng, "vfa", dev, over=over, tag=tag, rs=RS, cls=loads, f0=F0)
        rows = {}
        for cl in loads:
            key = f"{cl*1e12:g}pF"
            h = harmonics(H.RUNS / "sine" / f"vfa{tag}_{dev}" / f"cl{cl*1e12:g}p_2MHz" / "sine.txt")
            rows[key] = dict(sine[key], **h)
        res[name] = dict(clamp_ra=over["clamp_ra"], rb1=over["rb1"], op=v, loads=rows)
        OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
    print("\ncase       load    THD     H2      H3      H5    H2 phase   (dBc; 2 MHz, +-100 V input range)")
    for name in names:
        for key, r in res[name]["loads"].items():
            print(f"{name:9s} {key:>6s}  {r['thd_pct']:5.3f} % {r['h2_dBc']:6.1f}  {r['h3_dBc']:6.1f}  "
                  f"{r['h5_dBc']:6.1f}  {r['h2_phase_deg']:6.0f}")


if __name__ == "__main__":
    main()
