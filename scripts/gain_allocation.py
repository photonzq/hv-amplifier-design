"""How to split the loop gain between the op amp and the converter (Section 5.10): design C2 at
op-amp error gains g = R_FB/R_IN of 2.5, 3.5, 5 and 6, with the converter resistors scaled as g
(R_P = 1130 ohm x g/5) so that the crossover (Eq. 46) stays put, the input cascodes' bases moved
so that each still carries 9.4 mA (V_E = 9.36 mA x R_P), and R_G from Eq. (45) for a gain of 40.

Printed for each g: the values, the output offset, the crossover and phase margin (0 pF to 10 nF),
the bandwidth, the slew rate, the THD at 2 MHz into 300 pF, the output noise to 10 MHz, and the op
amp's largest output voltage during the 2 MHz sine and during the step.  Results go to
../sim/results/gain_allocation.json.  About a minute per gain.

Usage: python gain_allocation.py
"""
import json

import numpy as np

import hvamp_sim as H
import models
from ngspice_shared import NgSpice

OUT, RS, RFB, RF, I0, VBE = "mje15034", 47.0, 1000.0, 3900.0, 9.36e-3, 0.68
GAINS = (2.5, 3.5, 5.0, 6.0)


def values(g):
    rp = 1130.0 * g / 5
    beta_p = g / ((1 + g) * 40)
    return dict(rin=round(RFB / g, 1), rp=round(rp, 1), vce=round(I0 * rp + VBE, 2),
                rg=round(RF / (1 / beta_p - 1), 2))


def max_vop(folder, name):
    d = np.loadtxt(folder / name, skiprows=1)
    return float(np.max(np.abs(d[:, -1])))


def main():
    models.prepare()
    ng = NgSpice()
    res = {}
    for g in GAINS:
        o = values(g)
        tag = f"_g{g:g}"
        r = dict(values=o, op=H.check_op(ng, "opc2", OUT, over=o, tag=tag),
                 loop=H.check_loop(ng, "opc2", OUT, over=o, tag=tag, rs=RS, cls=(0, 300e-12, 1e-9, 10e-9)),
                 ac=H.check_ac(ng, "opc2", OUT, over=o, tag=tag, rs=RS, cls=(0, 300e-12)),
                 step=H.check_step(ng, "opc2", OUT, over=o, tag=tag, rs=RS, cls=(300e-12,)),
                 sine=H.check_sine(ng, "opc2", OUT, over=o, tag=tag, rs=RS, cls=(300e-12,), f0=2e6),
                 noise=H.check_noise(ng, "opc2", OUT, over=o, tag=tag, rs=RS))
        # the op amp's output voltage during the sine and the step (separate short runs)
        for kind, src, ctl in (("sine", "VIN in 0 DC 0 SIN(0 2.5 2e6)\n", H.sine_tran(2e6)[1].strip()),
                               ("step", "VIN in 0 DC 0 PULSE(-2.5 2.5 200n 1n 1n 1.8u 4u)\n", "tran 0.2n 1u 0 0.2n")):
            folder = H.RUNS / "gain_allocation" / f"g{g:g}_{kind}"
            vin0 = -2.5 if kind == "step" else 0.0
            body = H.bench("opc2", OUT, src, RS, 300e-12, o) + H.op_nodeset(ng, "opc2", OUT, o, RS, vin0=vin0)
            if kind == "sine":
                body += H.INTERP
            H.run(ng, H.write(folder, H.deck(f"vop {kind}", OUT, body, ctl + "\nwrdata v.txt v(x1.uo)"), "v.cir"))
            r[f"vop_max_{kind}_V"] = max_vop(folder, "v.txt")
        res[f"{g:g}"] = r
    print("\n g    R_IN   R_P    V_base  R_G    offset   PM (0/300p/1n/10n)          slew 300 pF   THD 2 MHz  noise   |v_op| sine/step")
    for g, r in res.items():
        o, lp = r["values"], r["loop"]
        pms = "/".join(f"{lp[k]['pm_deg']:.1f}" for k in ("0pF", "300pF", "1000pF", "10000pF"))
        st = r["step"]["300pF"]
        print(f"{g:>4s} {o['rin']:6.1f} {o['rp']:6.1f} {o['vce']:6.2f} {o['rg']:6.2f} {r['op']['v_out']*1e3:7.1f} mV  {pms:26s}  "
              f"{st['rise']['slew_V_per_us']:.0f}/{st['fall']['slew_V_per_us']:.0f} V/us  {r['sine']['300pF']['thd_pct']:.3f} %  "
              f"{r['noise']['vrms_to_10MHz']*1e3:.3f} mV  {r['vop_max_sine_V']:.2f}/{r['vop_max_step_V']:.2f} V")
    with open(H.RESULTS / "gain_allocation.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, default=str)


if __name__ == "__main__":
    main()
