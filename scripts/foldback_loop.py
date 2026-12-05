"""Section 5.13, Tables 23 and 24 and Figure 32: the loop that a fold transistor closes while it limits, measured at QF1's base,
and the loop that the current limiter QL1 closes while it limits, measured at QL1's base.

While the fold holds a fault with a large command, the main loop is saturated: the input stage is fully driven,
the VAS delivers its full current into the node bp, and QF1 takes it.  The output current then follows QF1's base,
which the network sets from the low-passed current, so QF1 closes a loop of its own (foldback_sim.py shows it
ringing).  The current limiter QL1 closes the same kind of loop without the low-pass, from the drop across R_O.
Middlebrook's double injection in the transistor's base lead measures such a loop's gain T in the operating point of
the fault:
  voltage injection: VINJ (AC 1) from the network's node (bf1, bl1) to the base side, T_v = -v(node, e)/v(base, e)
  current injection: IINJ (AC 1) from e into the base side, i1 = -i(VINJ) and i2 = i(VM2) (into the base),
                     T_i = -i1/i2
  T = (T_v T_i - 1)/(T_v + T_i + 2), as in pole_budget.py.
The reference e is the transistor's emitter node (outi for QF1, outi or m1 for QL1), not ground: the base-emitter
port, and for QF1 the network's shunt elements (RFB, CF), return to it, and it moves with the loop (taken from ground,
the injection reads the swing of outi and gives |T| near 1).  The crossover is where |T| falls through 1, the phase
margin is 180 deg plus T's phase there, and the gain margin is 1/|T| where T's phase reaches -180 deg.

Operating points: a short (1 mOhm) behind R_S with commands of 10, 50 and 100 V, and, for the fold, the load held at
-90 V by a source with a 100 V command, which is the state of a full-scale step into a large capacitor while the fold
holds it (V_CE about 205 V).

Fold loop: design A with the fold (R_S = 47 ohm) and the 10 ohm variant (CC1 = CC2 = 5.6 pF), with RB1 = 3016 ohm
as in foldback_sim.py, against the resistor RZ in series with CF (0: the network as first simulated), and with the
diodes in series with the fold transistors' collectors (option 'dq').
Limiter loop: design A behind 47 ohm and 10 ohm, each without and with the fold's sense resistors RF (without the
fold transistors: foldback_sim.py's case A_rf, RB1 = 3018 ohm), in shorts with 50 V and 100 V commands, where QL1
limits.
Results: ../sim/results/foldback_loop.json (summary and the curves of T).  Two small AC sweeps per case.

Usage: python foldback_loop.py [rz ...]          the fold loop (default RZ: 0 1 2.2 4.7 10 22)
       python foldback_loop.py dq [rz ...] [clead=220]   the fold loop with the collector diodes (default RZ: 10),
                                                   optionally with capacitors across the limiters' base resistors
       python foldback_loop.py limiter [cml ...]  the limiter loop, optionally with a Miller capacitor of cml pF
                                                   from each limiter transistor's collector to its base
"""
import json
import math
import re
import sys

import numpy as np

import hvamp_sim as H
import models
import pole_budget as PB
from foldback_sim import DEV, FOLD
from ngspice_shared import NgSpice

OUT = H.RESULTS / "foldback_loop.json"
DESIGNS = {"47": dict(rs=47.0, over=dict(PB.A, rb1="3016")),
           "10": dict(rs=10.0, over=dict(PB.A, cc="5.6p", rb1="3016"))}
POINTS = {"short10V": (10.0, None), "short50V": (50.0, None), "short100V": (100.0, None), "hold-90V": (100.0, -90.0)}
LIMITER = {"A47": dict(rs=47.0, over=dict(PB.A)),
           "A10": dict(rs=10.0, over=dict(PB.A, cc="5.6p")),
           "A47rf": dict(rs=47.0, over=dict(PB.A, fold=dict(FOLD, qf=0), rb1="3018")),
           "A10rf": dict(rs=10.0, over=dict(PB.A, cc="5.6p", fold=dict(FOLD, qf=0), rb1="3018"))}
SWEEP = "ac dec 50 100 1g\n"
QF1 = re.compile(r"^QF1 (\S+) bf1 outi (\S+)$", re.M)
QL1 = re.compile(r"^QL1 (\S+) bl1 (\S+) (\S+)$", re.M)


def body(rs, over, vcmd, vload, inject, which):
    """The bench in the fault's operating point with the injection in QF1's (which = 'fold') or QL1's base lead.
    Returns the deck body, the network's node, the emitter node (the reference) and the base-side node."""
    b = H.bench("vfa", DEV, f"VIN in 0 DC {vcmd / 40:g}\n", rs, 0, over)
    b += "RSHORT out 0 1m\n" if vload is None else f"VLOAD out 0 DC {vload:g}\n"
    pat, node, j, q = (QF1, "bf1", "bfj", "bfq") if which == "fold" else (QL1, "bl1", "blj", "blq")
    m = pat.search(b)
    assert m and len(pat.findall(b)) == 1, which
    emitter = "outi" if which == "fold" else m.group(2)
    inj = f"VINJ {j} {node} DC 0 AC 1\n" if inject == "v" else f"VINJ {j} {node} DC 0\nIINJ {emitter} {j} DC 0 AC 1\n"
    if which == "fold":
        line = f"QF1 {m.group(1)} {q} outi {m.group(2)}"
    else:
        line = f"QL1 {m.group(1)} {q} {m.group(2)} {m.group(3)}"
    return b[:m.start()] + line + "\n" + inj + f"VM2 {j} {q} DC 0" + b[m.end():], node, emitter, q


def margins(f, t):
    mag = np.abs(t)
    pt = np.degrees(np.unwrap(np.angle(t)))
    pt -= 360.0 * np.round(pt[0] / 360.0)          # T's phase starts within +-180 deg
    lf = np.log10(f)
    out = dict(t_dc_dB=float(20 * math.log10(mag[0])), phase_low_deg=float(pt[0]))
    k = np.nonzero((mag[:-1] >= 1) & (mag[1:] < 1))[0]
    if k.size:
        k = int(k[0])
        x = (0 - math.log10(mag[k])) / (math.log10(mag[k + 1]) - math.log10(mag[k]))
        out["f_c_MHz"] = float(10 ** (lf[k] + x * (lf[k + 1] - lf[k]))) / 1e6
        out["pm_deg"] = float(180 + pt[k] + x * (pt[k + 1] - pt[k]))
    j = np.nonzero((pt[:-1] > -180) & (pt[1:] <= -180))[0]
    if j.size:
        j = int(j[0])
        x = (-180 - pt[j]) / (pt[j + 1] - pt[j])
        m = 10 ** (math.log10(mag[j]) + x * (math.log10(mag[j + 1]) - math.log10(mag[j])))
        out["f_180_MHz"] = float(10 ** (lf[j] + x * (lf[j + 1] - lf[j]))) / 1e6
        out["gm_dB"] = float(-20 * math.log10(m))
    return out, pt


def vname(node):
    return "v(outi)" if node == "outi" else f"v(x1.{node})"


def measure(ng, tag, rs, over, vcmd, vload, which):
    folder = H.RUNS / "foldback_loop" / tag
    bv, node, emitter, q = body(rs, over, vcmd, vload, "v", which)
    bi = body(rs, over, vcmd, vload, "i", which)[0]
    # print only nodes that exist: one missing vector makes ngspice drop the whole print
    shown = ["v(outi)", "v(x1.o1)", "v(x1.bp)", vname(node), vname(q)] + (["v(x1.m1)"] if "fold" in over else [])
    opprint = "op\nprint " + " ".join(dict.fromkeys(shown)) + "\n"
    errs = H.run(ng, H.write(folder, H.deck(f"{which} loop v", DEV, bv, opprint + SWEEP + "wrdata tv.txt "
                                            + f"{vname(node)} {vname(node[:2] + 'j')} {vname(emitter)}"), "tv.cir"))
    errs += H.run(ng, H.write(folder, H.deck(f"{which} loop i", DEV, bi,
                                             SWEEP + "wrdata ti.txt v.x1.vinj#branch v.x1.vm2#branch"), "ti.cir"))
    log = (folder / "tv.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    dv, di = H.cols(folder / "tv.txt"), H.cols(folder / "ti.txt")
    f = dv[:, 0]
    ve = dv[:, 5] + 1j * dv[:, 6]
    tv = -(dv[:, 1] + 1j * dv[:, 2] - ve) / (dv[:, 3] + 1j * dv[:, 4] - ve)
    i1, i2 = -(di[:, 1] + 1j * di[:, 2]), di[:, 3] + 1j * di[:, 4]
    ti = -i1 / i2
    t = (tv * ti - 1) / (tv + ti + 2)
    out, pt = margins(f, t)
    vbe = val(vname(q)) - val(vname(emitter))
    i_ro = val("v(x1.o1)") - val("v(x1.m1)") if "fold" in over else val("v(x1.o1)") - val("v(outi)")
    out.update(i_out_A=i_ro, vce_V=120.0 - val("v(x1.o1)"), vbe_V=vbe, ic_mA=1e-14 * math.exp(vbe / 0.025852) * 1e3,
               errors=errs)
    print(f"{tag}: I {i_ro * 1e3:.0f} mA at {out['vce_V']:.0f} V, VBE {vbe:.3f} V; T(100 Hz) {out['t_dc_dB']:.1f} dB, "
          + (f"crossover {out['f_c_MHz']:.2f} MHz, PM {out['pm_deg']:.1f} deg" if "f_c_MHz" in out else "no crossover")
          + (f", GM {out['gm_dB']:.1f} dB at {out['f_180_MHz']:.2f} MHz" if "gm_dB" in out else ""), errs or "",
          flush=True)
    return out, dict(f=f.tolist(), mag_dB=(20 * np.log10(np.abs(t))).tolist(), ph_deg=pt.tolist())


def main():
    args = sys.argv[1:]
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"summary": {}, "curves": {}}
    if args[:1] == ["limiter"]:
        # 'limiter [cml ...]': the limiter loop, optionally with Miller capacitors (pF) from QL's collector to base;
        # 'limiter clead [pF ...]': with capacitors across the base resistors RL instead
        lead = args[1:2] == ["clead"]
        vals = [float(a) for a in args[(2 if lead else 1):]] or [0.0]
        for v in vals:
            for case, spec in LIMITER.items():
                for point in ("short50V", "short100V"):
                    vcmd, vload = POINTS[point]
                    key = f"L{case}_{point}" + ((f"_clead{v:g}" if lead else f"_cml{v:g}") if v else "")
                    over = dict(spec["over"], **({("clead" if lead else "cml"): f"{v:g}p"} if v else {}))
                    o, c = measure(ng, key, spec["rs"], over, vcmd, vload, "limiter")
                    o.update(case=case, point=point, **({"clead_pF": v} if lead else {"cml_pF": v}))
                    res["summary"][key], res["curves"][key] = o, c
    else:
        # 'dq [rz ...] [clead=<pF>]': the fold loop with the collector diodes, optionally with the limiter's capacitor
        clead = [a.split("=", 1)[1] for a in args if a.startswith("clead=")]
        args = [a for a in args if not a.startswith("clead=")]
        dq = args[:1] == ["dq"]
        rzs = [float(a) for a in (args[1:] if dq else args)] or ([10.0] if dq else [0.0, 1.0, 2.2, 4.7, 10.0, 22.0])
        for design, spec in DESIGNS.items():
            for point, (vcmd, vload) in POINTS.items():
                for rz in rzs:
                    fold = dict(FOLD, **({"rz": f"{rz:g}"} if rz else {}), **({"dq": 1} if dq else {}))
                    over = dict(spec["over"], fold=fold, **({"clead": f"{clead[0]}p"} if clead else {}))
                    key = (f"R{design}_{point}_rz{rz:g}" + ("_dq" if dq else "")
                           + (f"_clead{clead[0]}" if clead else ""))
                    o, c = measure(ng, key, spec["rs"], over, vcmd, vload, "fold")
                    o.update(design=design, point=point, rz_ohm=rz, dq=dq, clead_pF=float(clead[0]) if clead else 0.0)
                    res["summary"][key], res["curves"][key] = o, c
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
