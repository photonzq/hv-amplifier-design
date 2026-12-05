"""Full-power sine only.  Usage: python sine_only.py <design> <dev> <rs> <f0_MHz> [key=value ...]
(key=value pairs override the design's parameters, e.g. cdd=100n rd=100)"""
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


if __name__ == "__main__":
    design, dev, rs, f0 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]) * 1e6
    over = parse(sys.argv[5:])
    tag = "_rs%g" % rs + "".join(f"_{k}{v}" for k, v in over.items())
    models.prepare()
    ng = NgSpice()
    H.check_sine(ng, design, dev, over=over, tag=tag, rs=rs, cls=(0, 300e-12), f0=f0)
