"""Design C: an op amp (TI THS3001, current feedback) at a closed-loop gain of about 5 in place of
design A's discrete input stage, in two variants (hvamp_sim.py, designs 'opc1' and 'opc2'):

  C1 (opc1)  the op amp's supply currents, carried by common-base level shifters, are mirrored
             onto the high-impedance node through design A's cascodes;
  C2 (opc2)  the op amp drives the emitters of design A's input cascodes through resistors, and
             design A's collector resistors and VAS carry the current to the node.

The script prints the operating point of the parts the note's equations use (op-amp supply
currents, mirror and VAS currents, node voltages), then the loop gain (Middlebrook), the closed-loop
AC response and, with the argument 'large', the +-100 V steps, the full-power sines at 1 and 2 MHz
and the output noise.  Results go to ../sim/results/opamp_front_end.json.

With key=value overrides (for example path=ideal_mirror, C1 with exact current copiers in place of
its high-voltage mirrors), the runs and results are stored under the design's name followed by the
overrides, so the designs' own results stay as they are.

Usage: python opamp_front_end.py [opc1|opc2|both] [large] [key=value ...]
       python opamp_front_end.py bias [opc1|opc2|both] [key=value ...]   (RB1 for 50 mA of idle current)
"""
import json
import re
import sys

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

RS = 47.0
OUT = "mje15034"
PRINTS = {
    "opc1": ["v(x1.up)", "v(x1.un)", "v(x1.uo)", "v(inn)", "v(x1.bp)", "v(x1.bn)", "v(x1.m1)", "v(x1.k1)",
             "@q.x1.xqs1.q1[ic]", "@q.x1.xqs2.q1[ic]", "@q.x1.xqm2.q1[ic]", "@q.x1.xqm4.q1[ic]",
             "@q.x1.xq11.q1[ic]", "@q.x1.xq12.q1[ic]"],
    "opc2": ["v(x1.uo)", "v(x1.ni)", "v(inn)", "v(x1.e5)", "v(x1.e7)", "v(x1.a1)", "v(x1.b1)", "v(x1.bp)",
             "v(x1.bn)", "@q.x1.xq5.q1[ic]", "@q.x1.xq7.q1[ic]", "@q.x1.q9[ic]", "@q.x1.q10[ic]"],
}


def parse(args):
    over = {}
    for a in args:
        k, v = a.split("=", 1)
        try:
            over[k] = float(v) if re.fullmatch(r"[-+0-9.eE]+", v) else v
        except ValueError:
            over[k] = v
    return over


def op_detail(ng, design, over, tag=""):
    body = H.bench(design, OUT, "VIN in 0 DC 0\n", RS, 300e-12, over)
    folder = H.RUNS / "opamp_front_end" / f"{design}{tag}_op"
    H.run(ng, H.write(folder, H.deck(f"op {design}", OUT, body, "op\nprint " + " ".join(PRINTS[design]) +
                                     " v(out) i(vvp) i(vvn) i(vvpl) i(vvnl)"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    vals = {}
    for name in PRINTS[design] + ["v(out)", "i(vvp)", "i(vvn)", "i(vvpl)", "i(vvnl)"]:
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        vals[name] = float(m.group(1)) if m else float("nan")
    print(f"operating point of {design}:")
    for k, v in vals.items():
        unit, scale = ("mA", 1e3) if ("[ic]" in k or k.startswith("i(")) else ("V", 1)
        print(f"   {k:22s} {v*scale:10.4f} {unit}")
    return vals


def idle_current(ng, design, over, rb1):
    o = dict(over, rb1=rb1)
    body = H.bench(design, OUT, "VIN in 0 DC 0\n", RS, 0, o)
    folder = H.RUNS / "opamp_front_end" / f"{design}_bias"
    H.run(ng, H.write(folder, H.deck("bias", OUT, body, "op\nprint (v(x1.o1)-v(outi))/1"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")
    m = re.search(r"\(v\(x1\.o1\)-v\(outi\)\)/1\s*=\s*([-+0-9.eE]+)", log)
    return float(m.group(1))


def tune_rb1(ng, design, over, target=0.050):
    """Bisection on the bias spreader's RB1 for the output pair's idle current (50 mA), as for
    designs A and B."""
    lo, hi = 2400.0, 3100.0
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        if idle_current(ng, design, over, mid) < target:
            lo = mid
        else:
            hi = mid
    rb1 = round(0.5 * (lo + hi))
    print(f"{design}: RB1 = {rb1} ohm gives {idle_current(ng, design, over, rb1)*1e3:.2f} mA of output idle current")
    return rb1


def main():
    args = sys.argv[1:]
    if args and args[0] == "bias":
        models.prepare()
        ng = NgSpice()
        over = parse(args[2:])
        for design in (("opc1", "opc2") if args[1] == "both" else (args[1],)):
            tune_rb1(ng, design, over)
        return
    which = args.pop(0) if args and args[0] in ("opc1", "opc2", "both") else "both"
    large = "large" in args
    args = [a for a in args if a != "large"]
    over = parse(args)
    models.prepare()
    ng = NgSpice()
    out = {}
    # a variant (key=value overrides) keeps its own run folders and its own key in the results,
    # so that it never overwrites the runs of the designs as built (Figure 21 and Table 14 read them)
    tag = "".join(f"_{k}-{v}" for k, v in over.items())
    for design in (("opc1", "opc2") if which == "both" else (which,)):
        r = dict(op=op_detail(ng, design, over, tag))
        r["op_summary"] = H.check_op(ng, design, OUT, over=over, tag=tag)
        r["loop"] = H.check_loop(ng, design, OUT, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9, 10e-9))
        r["ac"] = H.check_ac(ng, design, OUT, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9))
        if large:
            r["step"] = H.check_step(ng, design, OUT, over=over, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9))
            r["sine2"] = H.check_sine(ng, design, OUT, over=over, tag=tag, rs=RS, cls=(0, 300e-12), f0=2e6)
            r["sine1"] = H.check_sine(ng, design, OUT, over=over, tag=tag, rs=RS, cls=(300e-12,), f0=1e6)
            r["noise"] = H.check_noise(ng, design, OUT, over=over, tag=tag, rs=RS)
        out[design + tag] = r
    path = H.RESULTS / "opamp_front_end.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for d, r in out.items():
        old.setdefault(d, {}).update(r)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(old, fh, default=str)


if __name__ == "__main__":
    main()
