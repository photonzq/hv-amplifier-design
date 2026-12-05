"""Overload tests with the current limiter: full-scale 2 MHz sine into 1 nF and 10 nF, a
+-100 V square wave into 10 nF, and recovery.  Usage: python overload.py <design> key=value ..."""
import sys
import hvamp_sim as H
import models
from ngspice_shared import NgSpice
from sine_only import parse

design = sys.argv[1]
over = parse(sys.argv[2:])
tag = "_ovl" + "".join(f"_{k}{v}" for k, v in over.items())
models.prepare()
ng = NgSpice()
H.check_op(ng, design, "mje15034", over=over, tag=tag)
H.check_sine(ng, design, "mje15034", over=over, tag=tag, rs=47, cls=(300e-12, 1e-9, 10e-9), f0=2e6)
H.check_step(ng, design, "mje15034", over=over, tag=tag, rs=47, cls=(10e-9,))
