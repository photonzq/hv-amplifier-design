"""Closed-form numbers of Section 6.2 (the MOSFET output stage), from the simulated operating points
and the models' parameters; no simulation.

  - the bias spreader's voltage and the drivers' class-A current (Eqs. 128-129), with the simulated
    gate-source voltages at 50 mA;
  - how finely RB1 must be set (Eq. 130), against the simulated change for RB1 + 1 %;
  - the charge that the conducting MOSFET must supply to the other one's drain-source capacitance
    (its body diode's junction, C_J0 / (1 + V/V_J)^M) when the output swings from -100 V to +100 V,
    and the supply power this costs at 2 MHz (Eqs. 131-132).

Usage: python mosfet_numbers.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = json.loads((ROOT / "sim" / "results" / "mosfet_output_stage.json").read_text(encoding="utf-8"))
FET = json.loads((ROOT / "sim" / "results" / "fet_model_check.json").read_text(encoding="utf-8"))

# body diodes of the onsemi models (sim/models/onsemi/*.lib, DbodyMOD): C_J0, M, V_J
BODY = {"FQP3P50": (652e-12, 0.42, 0.65), "FDP5N50NZ": (452e-12, 0.56, 0.47), "FQP5N50C": (620e-12, 0.32, 0.64)}
VS, VP, F0 = 120.0, 100.0, 2e6
RO, RD, RB2, IQ = 1.0, 430.0, 1000.0, 0.050


def junction_charge(cj0, m, vj, v1, v2):
    """Charge to take a junction capacitance C_J0 / (1 + V/V_J)^M from V1 to V2 (reverse bias)."""
    k = cj0 * vj / (1 - m)
    return k * ((1 + v2 / vj) ** (1 - m) - (1 + v1 / vj) ** (1 - m))


def main():
    print("Bias spreader and drivers (simulated operating points at 50 mA):")
    for dkey, pkey, rb1 in (("A", "fdp", 12688), ("A", "fqp", 11843)):
        op = RES[f"{dkey}_{pkey}"]["op"]
        vgs, vsg, vbb = op["v_gs_n"], op["v_sg_p"], op["v_bb"]
        i_rd = (vgs + vsg + 2 * IQ * RO) / RD
        vbe_qb = vbb / (1 + rb1 / RB2)
        print(f"   design {dkey}, pair {pkey}: V_GS + V_SG = {vgs:.2f} + {vsg:.2f} V; Eq. (129): I_RD = ({vgs:.2f} + {vsg:.2f} + "
              f"{2 * IQ * RO:.2f}) V / {RD:.0f} ohm = {i_rd * 1e3:.1f} mA (simulated {op['i_rd'] * 1e3:.1f} mA); "
              f"V_BB {vbb:.2f} V = (1 + {rb1}/1000) x {vbe_qb:.3f} V")
    print("How finely RB1 must be set (Eq. 130), design A with FQP3P50 and FDP5N50NZ:")
    op = RES["A_fdp"]["op"]
    gm_n = FET["FDP5N50NZ"]["op"]["0.05A_100V"]["gm"]
    gm_p = FET["FQP3P50"]["op"]["0.05A_100V"]["gm"]
    vbe_qb = op["v_bb"] / (1 + 12688 / RB2)
    dvbb = 0.01 * 12688 / RB2 * vbe_qb
    den = IQ * (1 / gm_n + 1 / gm_p) + 2 * IQ * RO
    print(f"   g_m at 50 mA: N {gm_n:.3f} S, P {gm_p:.3f} S; I_q (1/g_mN + 1/g_mP) = {IQ * (1 / gm_n + 1 / gm_p) * 1e3:.0f} mV; "
          f"2 I_q R_O = {2 * IQ * RO * 1e3:.0f} mV")
    print(f"   RB1 + 1 % raises V_BB by 0.01 x 12.688 x {vbe_qb:.3f} V = {dvbb * 1e3:.0f} mV, so dI_q/I_q = "
          f"{dvbb * 1e3:.0f} / {den * 1e3:.0f} = {dvbb / den * 100:.0f} % (simulated "
          f"{(op['iq_rb1_plus_1pct'] / op['iq'] - 1) * 100:.0f} %; bipolar stage "
          f"{(RES['A_bjt']['op']['iq_rb1_plus_1pct'] / RES['A_bjt']['op']['iq'] - 1) * 100:.0f} %)")
    print("Drain-source capacitance charged across the swing (Eqs. 131-132): V_DS from 20 V to 220 V")
    for part, (cj0, m, vj) in BODY.items():
        q = junction_charge(cj0, m, vj, VS - VP, VS + VP)
        p = 2 * VS * q * F0
        print(f"   {part}: C_J0 {cj0 * 1e12:.0f} pF, M {m}, V_J {vj} V: Q = {q * 1e9:.1f} nC "
              f"(average {q / (2 * VP) * 1e12:.0f} pF over 200 V); 2 V_S Q f = {p:.1f} W at 2 MHz")


if __name__ == "__main__":
    main()
