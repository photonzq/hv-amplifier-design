"""Designs A and B with in-production small-signal transistors.

Variants (key=value overrides of the design parameters):
  A_ksc     design A as in Table 5, KSC3503/KSA1381 throughout (the reference row of Table 8)
  A_fzt_kt  design A: FZT458/FZT558 (Diodes, 400 V, SOT-223) in the input and VAS cascodes;
            drivers KTC3503/KTA1381 (KEC, TO-126), simulated with the Fairchild KSC3503/KSA1381
            cards because their data sheets give the same figures
  A_fzt     design A with FZT458/FZT558 in every high-voltage small-signal position, drivers too
  B_fzt_kt  design B: FZT458/FZT558 cascodes and mirrors; KTC3503/KTA1381 drivers
  B_fzt     design B with FZT458/FZT558 everywhere
For each variant the bias-spreader resistor is chosen for about 50 mA of output idle
current, then the loop gain, AC response, steps, full-power sines, noise and the dissipation
of every high-voltage small-signal transistor are computed.
Usage: python swap_runs.py <variant> [extra key=value ...]"""
import json
import math
import re
import sys

import hvamp_sim as H
import models
from ngspice_shared import NgSpice
from sine_only import parse

A_BASE = dict(rt=66.5, rc=100, re=100, cc="3p", ilim=1)
B_BASE = dict(ri=135, rx=3.3, ilim=1, rf=1500, rg=38.46)
FZT = dict(hvn="FZT458", hvp="FZT558")
KT = dict(drvn="KSC3503", drvp="KSA1381")
VARIANTS = {
    # design A as in Table 5 (KSC3503/KSA1381 throughout): the reference row of Table 8
    "A_ksc": ("vfa", dict(A_BASE)),
    "A_fzt_kt": ("vfa", dict(A_BASE, **FZT, **KT)),
    "A_fzt": ("vfa", dict(A_BASE, **FZT)),
    "B_fzt_kt": ("cfa", dict(B_BASE, **FZT, **KT)),
    "B_fzt": ("cfa", dict(B_BASE, **FZT)),
    # FZT458/FZT558 only where the voltage is fixed (input cascodes); KTC3503/KTA1381 in the
    # positions whose collector swings with the output (VAS cascodes or mirror outputs) and
    # as drivers
    "A_fztin_kt": ("vfa", dict(A_BASE, **FZT, **KT, vcn="KSC3503", vcp="KSA1381")),
    "B_fztin_kt": ("cfa", dict(B_BASE, **FZT, **KT, vcn="KSC3503", vcp="KSA1381")),
}
DEV = "mje15034"


def iq_for(ng, design, over, rb1):
    res = H.check_op(ng, design, DEV, over=dict(over, rb1=f"{rb1:.4g}"), tag=f"_bias_{rb1:.4g}")
    return res["i_out_quiescent"]


def pick_rb1(ng, design, over, target=0.05):
    """Bisection on the spreader resistor for the target output idle current."""
    lo, hi = 2400.0, 3300.0
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        iq = iq_for(ng, design, over, mid)
        if iq < target:
            lo = mid
        else:
            hi = mid
    return round(0.5 * (lo + hi), 0)


def main():
    name = sys.argv[1]
    design, over = VARIANTS[name]
    over = dict(over, **parse(sys.argv[2:]))
    models.prepare()
    ng = NgSpice()
    rb1 = pick_rb1(ng, design, over) if "rb1" not in over else over["rb1"]
    over = dict(over, rb1=f"{rb1:g}" if not isinstance(rb1, str) else rb1)
    tag = f"_{name}" + "".join(f"_{k}{v}" for k, v in parse(sys.argv[2:]).items())
    res = dict(variant=name, design=design, over=over)
    res["op"] = H.check_op(ng, design, DEV, over=over, tag=tag)
    res["loop"] = H.check_loop(ng, design, DEV, over=over, tag=tag, rs=47, cls=(0, 300e-12, 1e-9, 10e-9))
    res["ac"] = H.check_ac(ng, design, DEV, over=over, tag=tag, rs=47, cls=(0, 300e-12, 1e-9))
    res["step"] = H.check_step(ng, design, DEV, over=over, tag=tag, rs=47, cls=(0, 300e-12, 1e-9))
    res["sine2M"] = H.check_sine(ng, design, DEV, over=over, tag=tag, rs=47, cls=(0, 300e-12), f0=2e6)
    res["sine1M"] = H.check_sine(ng, design, DEV, over=over, tag=tag, rs=47, cls=(300e-12,), f0=1e6)
    res["noise"] = H.check_noise(ng, design, DEV, over=over, tag=tag, rs=47)
    res["sspower"] = H.check_ss_power(ng, design, DEV, over=over, tag=tag, rs=47, cl=300e-12, f0=2e6)
    with open(H.RESULTS / f"swap{tag}.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, indent=1, default=str)


if __name__ == "__main__":
    main()
