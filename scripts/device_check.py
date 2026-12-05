"""Check the transistor models against their data sheets: f_T = |h_fe(1 MHz)| x 1 MHz at
a given collector current and V_CE (the data sheets' definition), and C_ob at V_CB = 30 V
(emitter open, f = 1 MHz).  Usage: python device_check.py"""
import math
import re

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

CASES = [  # device, polarity, I_C (A), V_CE (V)
    ("KSC3503", "n", 10e-3, 30), ("KSA1381", "p", 10e-3, 30),
    ("PMBTA42", "n", 10e-3, 20), ("PMBTA92", "p", 10e-3, 20),
    ("MJE15034", "n", 0.5, 10), ("MJE15035", "p", 0.5, 10),
    ("MJE15034", "n", 0.05, 10), ("MJE15035", "p", 0.05, 10),
    ("MJE15032", "n", 0.5, 10), ("MJE15033", "p", 0.5, 10),
    ("FZT458", "n", 10e-3, 20), ("FZT558", "p", 10e-3, 20),
    ("FZT458", "n", 50e-3, 20), ("FZT558", "p", 50e-3, 20),
]
INC = "".join(f'.include "{str(models.LIB.resolve()).replace(chr(92), "/")}/{f}"\n'
              for f in ("lv_models.lib", "PMBTA42.txt", "PMBTA92.txt", "onsemi_bjt.lib", "diodes_bjt.lib"))


def main():
    models.prepare()
    ng = NgSpice()
    for dev, pol, ic, vce in CASES:
        s = 1 if pol == "n" else -1
        folder = H.RUNS / "devices" / f"{dev}_{ic*1e3:g}mA"
        # f_T: emitter fed from a DC current source and AC-grounded, base held at 0 V DC
        # through 1 kH and driven with 1 A AC, collector at V_CE (AC ground)
        deck = (f"* fT {dev}\n{INC}VC c 0 DC {s*vce:g}\nX1 c b e {dev}\nLB b 0 1k\nIB 0 b DC 0 AC 1\n"
                + (f"IE e vng DC {ic:g}\nVNG vng 0 DC -20\n" if pol == "n" else f"IE vng e DC {ic:g}\nVNG vng 0 DC 20\n")
                + "CE e 0 1\n.control\nset wr_singlescale\nset wr_vecnames\nac lin 1 1meg 1meg\n"
                  "wrdata hfe.txt i(vc)\nop\nprint i(vc)\n.endc\n.end\n")
        H.run(ng, H.write(folder, deck, "ft.cir"))
        d = np.loadtxt(folder / "hfe.txt", skiprows=1, ndmin=2)
        hfe = abs(d[0, 1] + 1j * d[0, 2])
        log = (folder / "ft.log").read_text(encoding="utf-8")
        m = re.search(r"i\(vc\) = ([-+0-9.eE]+)", log)
        icdc = abs(float(m.group(1))) if m else float("nan")
        # C_ob: emitter open, base at 0 V, 1 V AC on the collector at V_CB = 20, 30 and 100 V
        cob = {}
        for vcb in (20, 30, 100):
            deck2 = (f"* Cob {dev}\n{INC}VC c 0 DC {s*vcb:g} AC 1\nX1 c 0 e {dev}\nRE e 0 1g\n.control\n"
                     "set wr_singlescale\nset wr_vecnames\nac lin 1 1meg 1meg\nwrdata cob.txt i(vc)\n.endc\n.end\n")
            H.run(ng, H.write(folder, deck2, f"cob{vcb}.cir"))
            d2 = np.loadtxt(folder / "cob.txt", skiprows=1, ndmin=2)
            cob[vcb] = abs(d2[0, 1] + 1j * d2[0, 2]) / (2 * math.pi * 1e6)
        print(f"{dev:9s} I_C {icdc*1e3:7.1f} mA, V_CE {vce:3d} V: |h_fe(1 MHz)| = {hfe:6.1f} -> f_T = {hfe:6.1f} MHz; "
              f"C_ob at 20/30/100 V = {cob[20]*1e12:5.2f}/{cob[30]*1e12:5.2f}/{cob[100]*1e12:5.2f} pF", flush=True)


if __name__ == "__main__":
    main()
