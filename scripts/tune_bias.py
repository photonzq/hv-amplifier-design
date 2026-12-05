"""Sweep the bias-spreader resistor RB1 and report the output-stage quiescent current."""
import sys
import hvamp_sim as H
import models
from ngspice_shared import NgSpice

design = sys.argv[1]
dev = sys.argv[2] if len(sys.argv) > 2 else "generic"
vals = sys.argv[3:] or ["2.7k", "2.8k", "2.9k", "3.0k"]
models.prepare()
ng = NgSpice()
for rb1 in vals:
    H.check_op(ng, design, dev, over=dict(rb1=rb1), tag=f"_rb1_{rb1}")
