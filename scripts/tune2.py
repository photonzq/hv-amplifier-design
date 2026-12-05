"""Quick loop/AC/op check of parameter overrides.
Usage: python tune2.py <design> <rs> <tag> key=value ..."""
import sys
import hvamp_sim as H
import models
from ngspice_shared import NgSpice
from sine_only import parse

design, rs, tag = sys.argv[1], float(sys.argv[2]), sys.argv[3]
over = parse(sys.argv[4:])
models.prepare()
ng = NgSpice()
H.check_op(ng, design, "mje15034", over=over, tag=f"_{tag}")
H.check_loop(ng, design, "mje15034", over=over, tag=f"_{tag}", rs=rs, cls=(0, 300e-12, 1e-9, 10e-9))
H.check_ac(ng, design, "mje15034", over=over, tag=f"_{tag}", rs=rs, cls=(0, 300e-12, 1e-9))
