"""Large-signal and noise performance of one design variant.
Usage: python perf.py <design> <dev> <rs> [key=value ...]   (values override the design's
parameters, e.g. rf=1500 rg=38.46 cc=8p)"""
import json
import sys

import hvamp_sim as H
import models
from ngspice_shared import NgSpice


def parse(args):
    over = {}
    for a in args:
        k, v = a.split("=", 1)
        try:
            over[k] = float(v)
        except ValueError:
            over[k] = v
    return over


design, dev, rs = sys.argv[1], sys.argv[2], float(sys.argv[3])
over = parse(sys.argv[4:])
tag = "_rs%g" % rs + "".join(f"_{k}{v}" for k, v in over.items())
models.prepare()
ng = NgSpice()
res = dict(over=over, rs=rs)
res["op"] = H.check_op(ng, design, dev, over=over, tag=tag)
res["step"] = H.check_step(ng, design, dev, over=over, tag=tag, rs=rs, cls=(0, 300e-12, 1e-9))
res["sine2M"] = H.check_sine(ng, design, dev, over=over, tag=tag, rs=rs, cls=(0, 300e-12), f0=2e6)
res["sine1M"] = H.check_sine(ng, design, dev, over=over, tag=tag, rs=rs, cls=(300e-12,), f0=1e6)
res["noise"] = H.check_noise(ng, design, dev, over=over, tag=tag, rs=rs)
with open(H.RESULTS / f"perf_{design}{tag}_{dev}.json", "w", encoding="utf-8", newline="\n") as fh:
    json.dump(res, fh, indent=1, default=str)
