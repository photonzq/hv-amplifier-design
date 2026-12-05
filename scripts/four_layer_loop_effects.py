"""What the boards' capacitance to ground does to design A's loop, from the closed-form estimates in
sim/results/inductance_breakdown_4layer.json (run inductance_breakdown.py four first) and the
note's pole plan (Section 3.5, Table F):

* the node's copper adds to C_node of Eq. (31), giving Eq. (88): bp and bn, and the drivers' base
  pins behind their stoppers, b13 and b14, which a stopper of a few tens of ohms does not separate
  from the node at the crossover; with CC1 = CC2 removed, C_node = 7.43 pF + board; the crossover
  (Eq. (22)), the loop gain at 2 MHz and the slew rate (Eq. (23)) scale as 1/C_node, as in Table F
  (2278 V/us, 7.59 / 7.2 MHz analytical crossover without load / with 10 nF and |T(2 MHz)| = 3.9
  at 13.43 pF);
* the drivers' emitter nets d1, d2 and the output bases b15, b16 add to C_eq of Eq. (35)
  (62.45 pF without load, 115.9 pF with 10 nF), which sets f_os of Eq. (36) with f_T,drv =
  153.7 MHz; the output stage's lag at the crossover is arctan(f_c / f_os);
* the ratio C_E/C_n' of Eq. (64) for each half: C_E is the output transistor's collector-base
  capacitance (28.8 pF for Q15, 33.7 pF for Q16) plus its half's emitter and base nets; C_n' is half
  of the node's capacitance beyond the base leads, (CC1 + CC2 + C_mu,11 + C_mu,12 + board) / 2,
  with the base pins b13 and b14 counted in it although they lie between the board's inductance and
  the package's, which bounds the ratio from below;
* outi's capacitance C sets the output pair's input resistance with a large load, Eq. (62)
  without r_b: R (1 - w_T R C) / (1 + (w R C)^2), R = R_S = 47 ohm, f_T,out = 60.5 MHz;
* the drivers' base pins with the cut-out extended beneath them (b13 and b14 voided like bp and bn):
  their capacitance and the NPN half's driver-base and C_B-to-base branches (inductance_breakdown.branch4).

b16 and b14 are taken equal to b15 and b13 (the halves are copies).  Each value is printed;
nothing is fitted.

Usage: python four_layer_loop_effects.py
"""
import json
import math
from pathlib import Path

import inductance_breakdown as IB

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "sim" / "results" / "inductance_breakdown_4layer.json"
OUT = ROOT / "sim" / "results" / "four_layer_loop_effects.json"

C_MU_NODE = 7.43          # pF, Q11-Q14 collector-base capacitances at the operating point (Section 3.5)
C_MU_VAS = 2.02 + 1.73    # pF, Q11 and Q12 alone: the part beyond the drivers' base leads (Eq. (63))
C_MU_15, C_MU_16 = 28.8, 33.7   # pF, the output transistors' collector-base capacitances (Eq. (35))
C_NODE_0 = 13.43          # pF, with CC1 = CC2 = 3 pF
SLEW_0 = 2278.0           # V/us at C_NODE_0 (Section 3.2, Table F)
FC_0 = (7.59, 7.2)        # MHz, analytical crossover without load / with 10 nF (Tables E, F)
T2_0 = 3.9                # |T(2 MHz)| without load, analytical (Table F)
C_EQ_0 = (62.45, 115.9)   # pF, Eq. (35) without load / with 10 nF
F_T_DRV = 153.7           # MHz
F_T_OUT = 60.5            # MHz
R_S = 47.0                # ohm
SLEW_NEED = 1257.0        # V/us, Eq. (1)


def re_zin(c_pf, f_hz):
    wt = 2 * math.pi * F_T_OUT * 1e6
    w = 2 * math.pi * f_hz
    c = c_pf * 1e-12
    return R_S * (1 - wt * R_S * c) / (1 + (w * R_S * c) ** 2)


def case(cap, cc=0.0):
    """One board with CC1 = CC2 = cc (pF each)."""
    tot = {k: v["total"] for k, v in cap.items()}
    node_copper = tot["bp"] + tot["bn"]
    base_pins = 2 * tot["b13"]
    node_board = node_copper + base_pins
    emit_npn = tot["d1"] + tot["b15"]
    emit_pnp = tot["d2"] + tot["b15"]
    emit_board = emit_npn + emit_pnp
    c_node = C_MU_NODE + 2 * cc + node_board
    cn_half = (2 * cc + C_MU_VAS + node_board) / 2
    out = dict(node_copper_pF=node_copper, base_pins_pF=base_pins, node_board_pF=node_board,
               emitter_board_pF=emit_board, C_node_pF=c_node,
               slew_V_per_us=SLEW_0 * C_NODE_0 / c_node, T_2MHz=T2_0 * C_NODE_0 / c_node,
               ce_cn_npn=(C_MU_15 + emit_npn) / cn_half, ce_cn_pnp=(C_MU_16 + emit_pnp) / cn_half,
               outi_pF=tot["outi"], ReZin_outi_100MHz=re_zin(tot["outi"], 100e6),
               ReZin_outi_400MHz=re_zin(tot["outi"], 400e6))
    for k, load in enumerate(("no load", "10 nF")):
        fc = FC_0[k] * C_NODE_0 / c_node
        c_eq = C_EQ_0[k] + emit_board
        fos = F_T_DRV * c_node / c_eq
        out[f"f_c MHz, {load}"] = fc
        out[f"C_eq pF, {load}"] = c_eq
        out[f"f_os MHz, {load}"] = fos
        out[f"output-stage lag deg, {load}"] = math.degrees(math.atan(fc / fos))
    return out


def base_pins_voided():
    """On each four-layer board with the planes also cut out beneath the drivers' base pins: C(b13), and
    the NPN half's driver-base and C_B-to-base branches with the node's cut-out alone and extended."""
    from parasitics.packages import STACKUPS
    out = {}
    for key, bd in STACKUPS.items():
        g = IB.L.build(heat_sink_face=False, tab_planes=False, board=bd)
        rec = dict(c_b13_pF=IB.net_capacitance(g, bd, ("b13",), void=("bp", "bn", "b13"))["b13"]["total"])
        for name in ("driver base", "CB to base"):
            a, b, _ = IB.branch_defs("NPN")[name]
            rec[f"{name} nH, node cut-out"] = IB.branch4(g, bd, a, b, None, void=("bp", "bn"))["total"]
            rec[f"{name} nH, extended"] = IB.branch4(g, bd, a, b, None, void=("bp", "bn", "b13", "b14"))["total"]
        out[key] = rec
    return out


def main():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    res = {"design (CC1 = CC2 = 3 pF, no board)": dict(
        C_node_pF=C_NODE_0, slew_V_per_us=SLEW_0, T_2MHz=T2_0,
        ce_cn_npn=C_MU_15 / ((6.0 + C_MU_VAS) / 2), ce_cn_pnp=C_MU_16 / ((6.0 + C_MU_VAS) / 2),
        **{f"f_os MHz, {l}": F_T_DRV * C_NODE_0 / C_EQ_0[k] for k, l in enumerate(("no load", "10 nF"))},
        **{f"output-stage lag deg, {l}": math.degrees(math.atan(FC_0[k] / (F_T_DRV * C_NODE_0 / C_EQ_0[k])))
           for k, l in enumerate(("no load", "10 nF"))},
        ReZin_outi_100MHz_15pF=re_zin(15.0, 100e6))}
    for key in d:
        res[f"{key}, CC1 = CC2 = 0"] = case(d[key]["capacitance"])
        if key == "two-layer":
            res[f"{key}, CC1 = CC2 = 3 pF"] = case(d[key]["capacitance"], 3.0)
        else:
            res[f"{key}, node cut-out, CC1 = CC2 = 0"] = case(d[key]["capacitance_void"])
            if key.endswith("7628"):
                res[f"{key}, node cut-out, CC1 = CC2 = 3 pF"] = case(d[key]["capacitance_void"], 3.0)
    for name, r in res.items():
        print(name)
        for k, v in r.items():
            print(f"   {k:34s} {v:9.2f}")
    print(f"(slew rate needed for a full-power 2 MHz sine, Eq. (1): {SLEW_NEED:.0f} V/us)")
    voided = base_pins_voided()
    res["cut-out extended beneath the drivers' base pins"] = {
        k: dict(v, base_pins_pF=2 * v["c_b13_pF"]) for k, v in voided.items()}
    print("cut-out extended beneath the drivers' base pins: b13 + b14 (pF) against over the planes; "
          "NPN driver base and C_B to base (nH), node cut-out -> extended:")
    for k, v in voided.items():
        print(f"   {k:16s} {2 * v['c_b13_pF']:6.2f} against {2 * d[k]['capacitance_void']['b13']['total']:6.2f};  "
              f"{v['driver base nH, node cut-out']:.2f} -> {v['driver base nH, extended']:.2f}, "
              f"{v['CB to base nH, node cut-out']:.2f} -> {v['CB to base nH, extended']:.2f}")
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print("written", OUT)


if __name__ == "__main__":
    main()
