"""Hand estimates for the heat sink's place in the field models (layout_parasitics_plan.md,
Section 12): the capacitance from each tab or paddle to the heat sink, the image of the base-emitter
lead pairs in the heat sink's face and of the TO-220's bond wires in its tab, the resonance of the
pads with a grounding strap, and the frequency up to which the heat sink can be treated as
quasi-static.  Each estimate prints its inputs and its result.

Dimensions come from parasitics/packages.py (the package drawings) and parasitics/layout_two_layer.py.
The pad's permittivity and thickness, the TO-126's paddle and the strap's inductance are assumptions;
they are stated where they are used, and every result scales with them as its formula shows.

Usage: python heat_sink_numbers.py
"""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parasitics.layout_two_layer import Y_BACK          # noqa: E402
from parasitics.packages import TO126, TO220, hole_side  # noqa: E402
from parasitics.panels import EPS_R                      # noqa: E402

EPS0 = 8.8541878128e-12     # F/m
MU0 = 4e-7 * math.pi        # H/m
C_LIGHT = 299792458.0       # m/s
GMR_RECT = 0.2235           # GMR of a thin rectangle of sides a and b: 0.2235 (a + b)
GMR_DISC = 0.5 * math.exp(-0.25)   # GMR of a round wire of unit diameter


def plate_capacitance(area_mm2: float, layers: list) -> float:
    """Parallel-plate capacitance (F) through dielectric layers [(thickness_mm, eps_r), ...]."""
    t_over_eps = sum(t / er for t, er in layers) * 1e-3
    return EPS0 * area_mm2 * 1e-6 / t_over_eps


def pair_inductance(b: float, gmr1: float, gmr2: float) -> float:
    """Loop inductance per unit length (H/m) of two parallel conductors b apart, with GMRs gmr1, gmr2."""
    return MU0 / (2 * math.pi) * (math.log(b / gmr1) + math.log(b / gmr2))


def image_reduction(b: float, d: float) -> float:
    """Reduction of a two-conductor loop's inductance per unit length (H/m) by its image in a
    perfectly conducting plane parallel to the loop's plane at distance d: the images carry the
    opposite currents 2d behind the conductors, so M' = (mu0 / 2 pi) ln(1 + b^2 / (2d)^2)."""
    return MU0 / (2 * math.pi) * math.log(1 + (b / (2 * d)) ** 2)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    t220, t126 = TO220(), TO126()
    er_pad, er_mould, er_al = EPS_R["insulator"], EPS_R["mould"], EPS_R["alumina"]

    print("1. Capacitance from each tab or paddle to the heat sink, insulated mounting")
    print(f"   pad: {Y_BACK} mm thick, eps_r {er_pad} (assumptions until a pad is chosen; C scales as eps_r / t)")
    a220 = t220.D * t220.H1 - math.pi * t220.P ** 2 / 4 + t220.D1 * (t220.E1 - t220.H1)
    c220 = plate_capacitance(a220, [(Y_BACK, er_pad)])
    print(f"   TO-220 bare back: D H1 - pi P^2/4 + D1 (E1 - H1) = {t220.D}*{t220.H1} - pi*{t220.P}^2/4 + "
          f"{t220.D1}*({t220.E1}-{t220.H1}) = {a220:.1f} mm^2")
    print(f"     C = eps0 A / (t / eps_r) = {c220 * 1e12:.1f} pF (parallel plate, no fringing)")
    side = hole_side(t126.mount_hole)
    z_h0 = t126.Hb - t126.mount_hole_z - side / 2           # hole's lower edge above the body's bottom
    paddle_top = t126.c_post + 7.0
    a126 = 6.0 * 7.0 - side * max(0.0, paddle_top - z_h0)
    t_mould = t126.paddle_y - t126.paddle_t / 2
    c126 = plate_capacitance(a126, [(t_mould, er_mould), (Y_BACK, er_pad)])
    print(f"   TO-126 paddle (assumed 6.0 x 7.0 mm less the hole, back {t_mould:.2f} mm inside the mounting face): "
          f"A = {a126:.1f} mm^2")
    print(f"     C = eps0 A / ({t_mould:.2f}/{er_mould} + {Y_BACK}/{er_pad}) = {c126 * 1e12:.2f} pF")
    film = 3.0 * 2 * t220.e + 2 * 1.5 * 2.0
    c_rs = plate_capacitance(film, [(0.6, er_al)])
    print(f"   R_S element to its tab (film 3.0 x {2 * t220.e:.2f} mm plus two 1.5 x 2.0 mm terminations "
          f"= {film:.1f} mm^2, over 0.6 mm alumina, eps_r {er_al}): {c_rs * 1e12:.1f} pF, split between outi and out")
    c_rails = 2 * c220 + 2 * c126
    print(f"   tabs and paddles on the rails (Q15, Q16, Q13, Q14): 2*{c220 * 1e12:.1f} + 2*{c126 * 1e12:.2f} "
          f"= {c_rails * 1e12:.1f} pF")

    print("\n2. Image of the external base-emitter lead pair in the heat sink's face")
    for name, b, w, t, d_ins, d_hot in (
            ("TO-220 (Q15, Q16)", 2 * t220.e, t220.b1, t220.c, Y_BACK + t220.A2 + t220.c / 2, t220.A2 + t220.c / 2),
            ("TO-126 (Q13, Q14)", 2 * t126.e, t126.lead_w, t126.lead_t, Y_BACK + t126.lead_back + t126.lead_t / 2,
             t126.lead_back + t126.lead_t / 2)):
        gmr = GMR_RECT * (w + t)
        lp = pair_inductance(b, gmr, gmr)
        print(f"   {name}: pins 1 and 3, b = {b:.2f} mm apart; lead {w} x {t} mm, GMR = 0.2235 ({w} + {t}) = {gmr:.3f} mm")
        print(f"     L' = (mu0/pi) ln(b / GMR) = {lp * 1e6:.3f} nH/mm")
        for label, d in (("insulated", d_ins), ("directly on the heat sink", d_hot)):
            m = image_reduction(b, d)
            print(f"     {label}: d = {d:.3f} mm, M'_img = (mu0/2pi) ln(1 + (b/2d)^2) = {m * 1e6:.3f} nH/mm "
                  f"= {100 * m / lp:.1f} % of L'")
    print("   (the leads face the heat sink from its lower edge, z = 0.5 mm, to the body, z = 4.0 mm: 3.5 mm)")

    print("\n3. Image of the TO-220's base and emitter bond wires in its tab")
    gw_e, gw_b = GMR_DISC * t220.d_wire_e, GMR_DISC * t220.d_wire_b
    y_front = t220.A1                                   # the tab's front face, from the tab's back
    for label, b, d, g1, g2 in (
            ("post end", 2 * t220.e, t220.A2 + t220.c / 2 - y_front, GMR_RECT * (t220.b + t220.c), GMR_RECT * (t220.b + t220.c)),
            ("die end", 2 * t220.pad_dx, t220.die_t, gw_e, gw_b)):
        lp = pair_inductance(b, g1, g2)
        m = image_reduction(b, d)
        print(f"   {label}: b = {b:.2f} mm, d = {d:.3f} mm from the tab's front face, L' = {lp * 1e6:.3f} nH/mm, "
              f"M'_img = {m * 1e6:.3f} nH/mm = {100 * m / lp:.0f} % of L'")

    print("\n4. The heat sink grounded through a strap: parallel resonance of its node")
    for c_extra in (0.0, 20e-12):
        c_h = c_rails + c_extra
        for l_s in (5e-9, 15e-9, 45e-9):
            f = 1 / (2 * math.pi * math.sqrt(l_s * c_h))
            print(f"   C_H = {c_h * 1e12:.0f} pF (pads {c_rails * 1e12:.0f} + heat sink to its surroundings "
                  f"{c_extra * 1e12:.0f}), L_strap = {l_s * 1e9:.0f} nH: f = 1/(2 pi sqrt(L C)) = {f / 1e6:.0f} MHz")

    print("\n5. Size of the heat sink against the wavelength")
    length = 0.096
    print(f"   longest dimension {length * 1e3:.0f} mm: lambda/10 at {C_LIGHT / (10 * length) / 1e6:.0f} MHz, "
          f"half a wavelength at {C_LIGHT / (2 * length) / 1e9:.2f} GHz")


if __name__ == "__main__":
    main()
