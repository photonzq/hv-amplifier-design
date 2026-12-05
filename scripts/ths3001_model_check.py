"""What ngspice makes of TI's THS3001 PSpice model, and whether the converted copy reproduces
the data sheet.

1. TI's file as downloaded (sim/models/ti/THS3001/ths3001.lib) and two changed copies
   are each loaded into the same small deck (non-inverting gain of 5 on +-15 V), and ngspice's
   messages and the operating point are printed:
     'original'      the file unchanged;
     'resistor_only' only the resistor with a model ("Re 28 29 Rt 50") made a plain resistor;
     'converted'     resistor made plain and every model name prefixed with THS3001_.
2. The file as used in the designs (unchanged) is compared with the data sheet (TI SLOS217I): quiescent current at
   +-15 V, -3 dB bandwidth at gains of 1, 2 and 5 with the recommended feedback resistors, slew
   rate for a 20 V step at a gain of 5, and output swing into 150 ohm.

Runs a handful of small decks (seconds).  Usage: python ths3001_model_check.py
"""
import re

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

TI = models.MODELS / "ti" / "THS3001" / "ths3001.lib"
FOLDER = H.RUNS / "ths3001_check"


def converted(raw):
    """The copy with both suspected PSpice-only constructs removed: the resistor with a model
    becomes a plain 50 ohm resistor, and every model name gets the prefix THS3001_."""
    lines = raw.splitlines()
    names = [ln.split()[1] for ln in lines if ln.strip().upper().startswith(".MODEL")]
    names = [n for n in names if n.upper() != "RT"]
    out = []
    for ln in lines:
        s = ln.strip()
        if s.upper().startswith(".MODEL RT "):
            continue
        s = re.sub(r"(?i)^Re\s+28\s+29\s+Rt\s+50\b", "Re 28 29 50", s)
        if s.upper().startswith(".MODEL"):
            tok = s.split(None, 2)
            s = f"{tok[0]} THS3001_{tok[1]} {tok[2]}"
        elif s and not s.startswith(("*", "+", ".")):
            for n in sorted(names, key=len, reverse=True):
                s = re.sub(r"(?<![\w])" + re.escape(n) + r"(?![\w])", f"THS3001_{n}", s)
        out.append(s)
    return "\n".join(out)


def variant(kind):
    """Model text for one of the three variants of part 1."""
    raw = TI.read_text(encoding="latin-1").replace("\r", "")
    if kind == "original":
        return raw
    if kind == "resistor_only":
        return re.sub(r"(?m)^Re\s+28\s+29\s+Rt\s+50", "Re 28 29 50", raw)
    return converted(raw)


def bench(gain, rf, rl=150.0, src="VIN in 0 DC 0 AC 1\n"):
    rg = rf / (gain - 1) if gain > 1 else None
    s = "VCC vcc 0 DC 15\nVEE vee 0 DC -15\n" + src + "XU1 in inv vcc vee out THS3001\n"
    s += f"RF out inv {rf:g}\n" + (f"RG inv 0 {rg:g}\n" if rg else "") + f"RL out 0 {rl:g}\n"
    return s


def run(ng, name, model_text, body, control):
    deck = f"* {name}\n{model_text}\n{body}.control\nset wr_singlescale\nset wr_vecnames\n{control}\n.endc\n.end\n"
    path = H.write(FOLDER / name, deck, "deck.cir")
    errs = H.run(ng, path)
    return path.with_suffix(".log").read_text(encoding="utf-8"), errs


def part1(ng):
    print("1. loading TI's file into ngspice")
    for kind in ("original", "resistor_only", "converted"):
        log, errs = run(ng, f"load_{kind}", variant(kind), bench(5, 560),
                        "op\nprint v(out) v(inv) i(vcc) i(vee) @r.xu1.re[resistance]")
        msgs = [ln.strip() for ln in re.split(r"(?=std(?:out|err) )", log)
                if re.search(r"error|warning|unknown|unrecogn|not found|can't|cannot|syntax", ln, re.I)]
        vals = dict(re.findall(r"(i\(vcc\)|v\(out\)|@r\.xu1\.re\[resistance\])\s*=\s*([-+0-9.eE]+)", log))
        print(f"   {kind:14s}: {len(msgs)} error/warning lines; I(VCC) = {vals.get('i(vcc)', 'n/a')}, "
              f"V(out) = {vals.get('v(out)', 'n/a')}, Re = {vals.get('@r.xu1.re[resistance]', 'n/a')} ohm")
        for m in msgs[:6]:
            print("      ", m[:160])


def part2(ng):
    print("2. the model as used (TI's file unchanged) against the data sheet (TI SLOS217I)")
    text = variant("original")
    log, _ = run(ng, "iq", text, bench(5, 560), "op\nprint i(vcc) i(vee)")
    iq = float(re.search(r"i\(vcc\)\s*=\s*([-+0-9.eE]+)", log).group(1))
    print(f"   quiescent current at +-15 V: {abs(iq)*1e3:.2f} mA (data sheet 6.6 mA typical, p. 6)")
    for gain, rf, ds in ((1, 1000, "420 MHz"), (2, 680, "385 MHz"), (5, 560, "350 MHz"), (5, 1000, "-")):
        name = f"ac_g{gain}_rf{rf}"
        run(ng, name, text, bench(gain, rf), "ac dec 100 1meg 2g\nwrdata ac.txt v(out)")
        d = H.cols(FOLDER / name / "ac.txt")
        f, h = d[:, 0], np.abs(d[:, 1] + 1j * d[:, 2])
        g0 = h[0]
        k = np.nonzero(h < g0 / np.sqrt(2))[0]
        f3 = f[k[0]] if k.size else float("nan")
        print(f"   gain {gain}, RF {rf} ohm: -3 dB at {f3/1e6:.0f} MHz, peaking {20*np.log10(h.max()/g0):.2f} dB "
              f"(data sheet {ds}, p. 5)")
    src = "VIN in 0 DC 0 PULSE(-2 2 20n 0.3n 0.3n 200n 400n)\n"
    run(ng, "slew_g5", text, bench(5, 1000, src=src), "tran 0.05n 300n\nwrdata tr.txt v(out)")
    d = H.cols(FOLDER / "slew_g5" / "tr.txt")
    t, v = d[:, 0], d[:, 1]
    sr = np.max(np.abs(np.gradient(v, t)))
    print(f"   slew rate, 20 V step at gain 5, RF 1 kohm, 150 ohm: {sr/1e6:.0f} V/us "
          f"(data sheet 6300 V/us, p. 5); output {v.min():.2f} to {v.max():.2f} V")
    run(ng, "swing", text, bench(5, 1000, src="VIN in 0 DC 0 PULSE(-4 4 20n 1n 1n 200n 400n)\n"),
        "tran 0.1n 400n\nwrdata tr.txt v(out)")
    d = H.cols(FOLDER / "swing" / "tr.txt")
    print(f"   output swing into 150 ohm, overdriven: {d[:, 1].min():.2f} to {d[:, 1].max():.2f} V "
          f"(data sheet +-12.8 V typical, p. 6)")


def main():
    models.prepare()
    ng = NgSpice()
    part1(ng)
    part2(ng)


if __name__ == "__main__":
    main()
