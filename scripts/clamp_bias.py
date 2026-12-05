"""RB1 for 50 mA of output idle current in every bipolar design, with the clamp across the
drivers' link (hvamp_sim.CLAMP: 2N3904, RCA 820 ohm, RCB 1 kOhm).

The clamp adds about 5.7 mA (its collector current and its divider's) to the drivers'
standing current, which raises their base-emitter voltages, so RB1 must rise slightly to
keep 50 mA in the output pair.  For each design the script prints RB1 and, at that point,
the output idle current, the voltage across the link, the drivers' and the clamp's
currents and the spreader voltage.  Results go to ../sim/results/clamp_bias.json.

Usage: python clamp_bias.py [design ...]      (default: all)
"""
import json
import re
import sys

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

DEV = "mje15034"
A_BASE = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1)
DESIGNS = {
    "A": ("vfa", A_BASE),
    "B": ("cfa", dict(ri=135, rx=3.3, ilim=1, rf=1500, rg=38.46)),
    "A1": ("vfa", dict(A_BASE, hvn="FZT458", hvp="FZT558", drvn="KSC3503", drvp="KSA1381",
                       vcn="KSC3503", vcp="KSA1381")),
    "A2": ("vfa", dict(A_BASE, hvn="FZT458", hvp="FZT558", n_drv=2, rd=100)),
    "C1": ("opc1", {}),
    "C2": ("opc2", {}),
    # design A with a second output pair on the same drivers (Section 5.5), 25 mA in each pair,
    # so that the total idle current stays at the single pair's 50 mA
    "A_2pairs": ("vfa", dict(A_BASE, n_out=2), 0.025),
}
OUT = H.RESULTS / "clamp_bias.json"


def op(ng, design, over, tag):
    body = H.bench(design, DEV, "VIN in 0 DC 0\n", 47.0, 0, over)
    folder = H.RUNS / "clamp_bias" / f"{design}_{tag}"
    names = ["(v(x1.o1)-v(outi))/1", "v(x1.d1)", "v(x1.d2)", "v(x1.bp)", "v(x1.bn)",
             "@q.x1.xq13.q1[ic]", "@q.x1.xq14.q1[ic]", "@q.x1.qc[ic]"]
    H.run(ng, H.write(folder, H.deck("op", DEV, body, "op\nprint " + " ".join(names) + "\n"), "op.cir"))
    log = (folder / "op.log").read_text(encoding="utf-8")

    def val(name):
        m = re.search(re.escape(name) + r"\s*=\s*([-+0-9.eE]+)", log)
        return float(m.group(1)) if m else float("nan")
    n_drv = int(over.get("n_drv", 1))
    return dict(iq_A=val(names[0]), v_link_V=val("v(x1.d1)") - val("v(x1.d2)"),
                v_bb_V=val("v(x1.bp)") - val("v(x1.bn)"),
                i_drv13_A=val(names[5]) * n_drv, i_drv14_A=abs(val(names[6])) * n_drv, i_clamp_A=val(names[7]))


def tune_rb1(ng, design, over, key, target):
    lo, hi = 2300.0, 3100.0
    for _ in range(16):
        mid = 0.5 * (lo + hi)
        if op(ng, design, dict(over, rb1=f"{mid:.2f}"), key)["iq_A"] < target:
            lo = mid
        else:
            hi = mid
    return round(0.5 * (lo + hi))


def tune(ng, key):
    design, over, *rest = DESIGNS[key]
    target = rest[0] if rest else 0.050
    over = dict(over)
    if target != 0.050:
        # a different idle current puts a different voltage across the link, so the clamp's
        # upper resistor is re-set for the same 5 mA of clamp current at idle
        lo, hi = 500.0, 1000.0
        for _ in range(11):
            mid = 0.5 * (lo + hi)
            o = dict(over, clamp_ra=f"{mid:.1f}")
            o["rb1"] = str(tune_rb1(ng, design, o, key, target))
            if op(ng, design, o, key)["i_clamp_A"] > 5e-3:
                lo = mid
            else:
                hi = mid
        over["clamp_ra"] = str(round(0.5 * (lo + hi)))
    rb1 = tune_rb1(ng, design, over, key, target)
    v = op(ng, design, dict(over, rb1=str(rb1)), key)
    v1 = op(ng, design, dict(over, rb1=f"{rb1 * 1.01:.2f}"), key)
    v["rb1"] = rb1
    v["clamp_ra"] = over.get("clamp_ra", H.CLAMP["clamp_ra"])
    v["iq_rb1_plus_1pct_A"] = v1["iq_A"]
    print(f"{key:3s} ({design}): RB1 = {rb1} ohm; idle {v['iq_A']*1e3:.2f} mA ({v1['iq_A']*1e3:.1f} mA with RB1 + 1 %), "
          f"link {v['v_link_V']:.4f} V, V_BB {v['v_bb_V']:.4f} V, drivers {v['i_drv13_A']*1e3:.1f}/{v['i_drv14_A']*1e3:.1f} mA, "
          f"clamp {v['i_clamp_A']*1e3:.2f} mA", flush=True)
    return v


def main():
    keys = sys.argv[1:] or list(DESIGNS)
    models.prepare()
    ng = NgSpice()
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for key in keys:
        res[key] = tune(ng, key)
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
