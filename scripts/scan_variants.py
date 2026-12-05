"""Compare stabilisation variants of a design: loop phase margin with capacitive loads and
the closed-loop response at the load.  Usage: python scan_variants.py <design> <dev> <set>"""
import json
import sys

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

SETS = {
    "first": [
        ("base", {}, 33.0),
        ("rs47", {}, 47.0),
        ("rs100", {}, 100.0),
        ("drvfb", dict(fb_tap="driver"), 33.0),
        ("zobel", dict(rz=22, cz="2.2n"), 33.0),
        ("dual1M", dict(fb_tap="dual", ra=1000, ca="160p"), 33.0),
    ],
}

design, dev, which = sys.argv[1], sys.argv[2], sys.argv[3]
models.prepare()
ng = NgSpice()
out = {}
for tag, over, rs in SETS[which]:
    lp = H.check_loop(ng, design, dev, over=over, tag=f"_{tag}", rs=rs, cls=(0, 100e-12, 300e-12, 1e-9, 10e-9))
    ac = H.check_ac(ng, design, dev, over=over, tag=f"_{tag}", rs=rs, cls=(0, 100e-12, 300e-12, 1e-9, 10e-9))
    out[tag] = dict(over=over, rs=rs, loop=lp, ac=ac)
H.RESULTS.mkdir(parents=True, exist_ok=True)
with open(H.RESULTS / f"scan_{which}_{design}_{dev}.json", "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, indent=1, default=str)
