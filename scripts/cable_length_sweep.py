"""SPICE check of the overload contour of Figure 43b along 2 MHz: design A at full power (2.5 V at the input,
100 V commanded) into 300 pF at the end of RG-58 of 16 lengths from 1 m to 46.6 m, behind R_S = 47 ohm.
Each run is cable_stability.tran's full-power sine (cable as a ladder of 0.1 m sections, 45 us of settling,
the last four periods read), so the runs match Table 41's.

Lengths: below the predicted onset (1-4 m), across it (4.3 m), inside the band of overload (5-36 m, with
21.8 m where the cable's input looks like a short), across its end (39 m) and up to 46.6 m, where the input
looks open.

Per length: the load's amplitude and THD, the peak and rms current in R_S, the NPN output transistor's
dissipation (from cable_stability.tran), and the fundamentals of the voltage at outi and of the current in
R_S over the same four periods.  Results go to ../sim/results/cable_length_sweep.json, written after each
length.

Usage: python cable_length_sweep.py
"""
import json
import time

import numpy as np

import cable_stability as CS
import hvamp_sim as H
import models
from ngspice_shared import NgSpice

F0 = 2e6
LENGTHS = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 12.0, 17.0, 21.8, 27.0, 32.0, 36.0, 39.0, 42.0, 46.6]
OUT = H.RESULTS / "cable_length_sweep.json"


def fundamental(t, x, n=4096):
    """Amplitude at F0 over the four periods kept (t spans them)."""
    tu = np.linspace(t[0], t[0] + 4 / F0, n, endpoint=False)
    return float(np.abs(np.fft.rfft(np.interp(tu, t, x)))[4] * 2 / n)


def main():
    models.prepare()
    ng = NgSpice()
    res = {}
    t0 = time.time()
    for length in LENGTHS:
        key = f"sweep RG-58 {length:g} m"
        rec, cur = CS.tran(ng, key, ("RG-58", length, 300e-12), "sine")
        t = np.array(cur["t"])
        rec["outi_amp_V"] = fundamental(t, np.array(cur["v_outi"]))
        rec["i_fund_A"] = fundamental(t, np.array(cur["i_rs"]))
        rec["length_m"] = length
        res[f"{length:g}"] = rec
        OUT.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8", newline="\n")
        print(f"   {length:g} m: outi fundamental {rec['outi_amp_V']:.1f} V, current fundamental {rec['i_fund_A']:.3f} A "
              f"({time.time() - t0:.0f} s)", flush=True)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
