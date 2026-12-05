"""The reference two-layer layout of design A's output stage and of the loops that couple to its
input (the plan's Section 2), as a Geometry.  Second version, with the two halves joined
symmetrically; the first version is kept in scripts_archive/parasitics_history/.

The board
---------
1.6 mm FR-4 with 35 um copper on both sides (packages.Board).  x runs along the heat sink, y into
the board, z up from the top surface of the dielectric.  The board spans 0 < x < 100 mm and
-5 < y < 60 mm; the heat sink's face is the plane y = 0, and the parts on it stand 4 mm above the
board with their leads straight down through it.

Why the layout looks as it does
-------------------------------
Every part on the heat sink has its tab or flat face against it, so all of them show the board the
same pin order, and the PNP half can only be a copy of the NPN half shifted along x, not its mirror
image.  Each half's own connections (base stoppers, emitter resistor, limiter, decoupling) are
therefore drawn as shifted copies of each other, and what is made symmetric is where the halves
join:
* the output: the emitter resistors R_O1 and R_O2 meet at one point, the outi star, midway between
  their outi pads, through equal runs on the bottom layer.  R_S's outi lead is joined to the star
  by a short trace, and the feedback string R_F starts at the star, so both halves see the same
  inductance up to the point that the loop holds.
* the node: CB joins bp and bn where the VAS cascodes connect (bp_src, bn_src), midway between the
  drivers' base pins, and the node runs from there to each driver's stopper along equal paths.
* the drivers' link: RD and CDD sit midway between the drivers' emitters, and the output
  transistors' stoppers RX15 and RX16 stand perpendicular to the row of pins, so that the links d1
  and d2 from each driver's emitter to its output transistor's base are equally long.
QB and QC need only thermal contact with the heat sink (Section 3.1 of the note), while CB and CDD
carry their high-frequency currents.  They therefore stand beside the output transistors (QC
beside Q15, QB beside Q16), and their DC connections run along rows of their own on the bottom
layer.  R_S takes the place between the drivers, and the output connector is a vertical SMA in
front of it.  Mounted with their flat faces against the heat sink, the TO-92s show the pin order
E, B, C along +x (style 1, packages.py).

Placement along the heat sink (x of the centre): Q15 20.2, QC 28.6, Q13 36.0, R_S 45.5, Q14 64.0,
QB 71.1, Q16 79.3.  The spacing makes d1 and d2 equal (15.55 mm along row D), puts the outi star
midway between the outi pads of R_O1 and R_O2, and leaves room for QB and QC between each output
transistor and its driver.

The bottom layer
----------------
A ground pour from y = 9.0 mm inwards, unbroken.  Below the row of pins, from the pins outwards:
* the rails, as 4.7 mm wide strips under the heat sink's overhang (y < 0.6 mm), joined to the
  collectors through their pins;
* row C0 (y = 4.0 mm, QB's emitter to bn), row C1 (y = 4.6 mm, QC's emitter to d2) and row C2
  (y = 5.4 mm, QB's collector to bp), 0.4 mm wide; they carry DC only;
* row O (y = 6.55 mm): outi, from R_O1's outi pad to R_O2's, with the star at its middle;
* row D (y = 7.9 mm): d1 from RX15's via to the drivers' link, and d2 from the link to RX16's via;
  the drivers' emitters reach it through short traces on the top layer and vias.
Every via is the standard 0.4 mm finished hole with a 0.8 mm pad (packages.via); the lead holes of
the parts follow their leads (packages.py), and the SMA's legs, 1.0 mm here, follow the connector
once one is chosen.

The top layer carries the parts, the signal traces and the decoupling: a 1210 capacitor at each
collector pin with its own ground via; R_O1 and R_O2 (2512) at the output transistors' emitters
with the limiter transistors QL1, QL2 (SOT-23) and their base resistors R_L1, R_L2 (0603) tapping
the resistors' pads; RD (0805) and CDD (1206) between the vias of d1 and d2; CC1 and CC2 (1206)
from bp and bn to ground; CB (0805) between bp_src and bn_src; R_F as three 1206 parts from the star
up the middle of the board to the inverting input, passing between CB's pads, and R_G (0805) from
there to ground; the input connector with R_TERM (0805) at the left edge.  The base stoppers
(option ``stopper_pads``, on by default): a 0603 at each driver's base pin, RX13 and RX14, in the
trace to bp or bn, and a 0603 at each output transistor's base pin, RX15 and RX16, standing along
y with a via at its far end down to row D.  The VAS cascodes, the input stage and the bias
resistors are not drawn: the traces end where they would connect, and the netlist connects them
there.  Parts that carry only DC (the bias spreader's and the clamp's dividers) are left out.

For FastHenry, the heat sink's face is a plane of its own (option ``heat_sink_face``, kind 'heat
sink', net hs), and so are the TO-220s' tabs, the TO-126s' paddles and R_S's tab (packages.py), so
that the currents the loops induce in them are solved; the capacitance model keeps the solids.

Alternatives that this layout does not take (layout_parasitics_plan.md, Section 2): the PNP half on
the opposite face of a heat-sink bar running through the middle of the board, which makes the
halves point-symmetric so that every connection is identical; and a four-layer board with a
ground plane on layer 2 under the whole stage, which would roughly halve every trace's inductance.

Net names: vp, vn (rails), bp, bn (node), d1, d2 (drivers' emitters), b13, b14, b15, b16 (the
transistors' base pins, between pin and stopper), e15, e16 (output emitters before R_O), outi, out
(output connector), inv, ninv (amplifier inputs), in (input connector), gnd (pour and ground pads),
hs (heat sink, insulated from the tabs except R_S's, whose tab is isolated from its element by
construction and mounted directly).
"""
from __future__ import annotations

from .geometry import Geometry, Plane
from .packages import (TO126, TO220, Board, Board4, chip, sot23, to92, to126_transistor, to220_resistor,
                       to220_transistor, via)

BOARD = Board()
Y_BACK = 0.15          # insulating pad between the heat sink's face (y = 0) and each tab
Z_BODY = 4.0           # the parts on the heat sink stand 4 mm above the board
W_SIG = 0.8            # signal trace width
W_PWR = 1.5            # decoupling traces
W_OUT = 1.0            # outi and output traces
W_DC = 0.4             # DC-only links of QB and QC
W_RAIL = 4.7           # rail strips on the bottom
POUR_Y0 = 9.0          # the bottom pour starts here
# placement along the heat sink (module docstring)
X = dict(Q15=20.2, QC=28.6, Q13=36.0, RS=45.5, Q14=64.0, QB=71.1, Q16=79.3)
# rows on the bottom layer
Y_C0, Y_C1, Y_C2, Y_O, Y_D = 4.0, 4.6, 5.4, 6.55, 7.9
Y_VAS = 24.0           # where the VAS cascodes connect to bp and bn
# Every via is the standard 0.4 mm finished hole with a 0.8 mm pad (packages.via); the rows are
# spaced so that a via's pad clears the neighbouring rows by at least 0.2 mm.
# The heat sink's face for FastHenry (option heat_sink_face): a plane of aluminium alloy 6063, the
# usual alloy of extruded heat sinks, at about 30 MS/m (52 % IACS; the alloy of a chosen part may
# differ).  It is 0.3 mm thick, which is ten skin depths at 10 MHz (29 um) and three at 1 MHz
# (92 um), so it shields as the 25 mm extrusion does from about 1 MHz up.  Five filaments through it
# with the ratio 6 make the outermost 0.3 / (2 (1 + 6) + 36) = 6 um, against 9.2 um at 100 MHz and
# 5.3 um at 300 MHz.
SIGMA_HS = 3.0e4       # S/mm
HS_FACE_T = 0.3
HS_NHINC, HS_RH = 5, 6.0


def _xy(g: Geometry, name: str) -> tuple:
    """(x, y) of a node."""
    p = g.nodes[name].p
    return (p[0], p[1])


def _trace(g: Geometry, name: str, pts, w: float, net: str, first=None, last=None, layer="top", board=BOARD):
    """A trace on the top or bottom copper through the (x, y) points."""
    z = board.z_top if layer == "top" else board.z_bot
    return g.path(name, [(x, y, z) for x, y in pts], w, board.t_cu, net, first=first, last=last, kind="trace")


# clearance holes in the inner planes (radius), by the kind of hole: a via's 0.8 mm pad plus 0.2 mm,
# a lead's pad plus 0.2 mm
ANTIPAD = {"via": 0.6, "TO-220": 1.0, "TO-126": 0.9, "TO-92": 0.7, "SMA": 0.95}


def build(stopper_pads: bool = True, heat_sink_face: bool = True, hs_pitch: float = 1.0,
          tab_planes: bool = True, board=BOARD, plane_pitch: float = 1.0) -> Geometry:
    """The layout as a Geometry.  ``stopper_pads``: the base stoppers' pads (module docstring).
    ``heat_sink_face``: the heat sink's face as a FastHenry plane of node spacing ``hs_pitch``
    (mm); the solid that the capacitance model uses is always there.  ``tab_planes``: the tabs and
    paddles as FastHenry planes, or (False) as the single strip from the collector strap to the die
    (packages.py), which the closed-form breakdown uses.  ``board``: Board (two layers) or Board4
    (four layers: ground planes on L2 and L3 of node spacing ``plane_pitch``, every ground via ending at
    L2, the rest of the layout unchanged)."""
    g = Geometry("reference two-layer layout, design A output stage (symmetric joins)")
    b = board
    four = isinstance(b, Board4)

    def _t(g_, name, pts, w, net, first=None, last=None, layer="top"):
        return _trace(g_, name, pts, w, net, first, last, layer, b)

    def gvia(name, x, y, **kw):
        """A ground via: to the bottom pour on two layers, into L2 on four."""
        return via(g, name, x, y, "gnd", b, bottom_z=(b.z_l2 if four else None), **kw)
    sp, tp = stopper_pads, tab_planes
    # ---------------------------------------------------------------- heat sink, board, insulators
    g.solid("heat_sink", (2.0, 98.0), (-25.0, 0.0), (0.5, 45.0), "conductor", "hs", label="heat sink")
    if heat_sink_face:
        g.plane(Plane("hs_face", "y", -HS_FACE_T / 2, (2.0, 98.0), (0.5, 45.0), HS_FACE_T, hs_pitch, net="hs",
                      sigma=SIGMA_HS, nhinc=HS_NHINC, rh=HS_RH, kind="heat sink", in_capacitance_model=False))
    g.solid("board", (0.0, 100.0), (-5.0, 60.0), (-b.h_d, 0.0), "dielectric", "FR4", label="board")
    # ---------------------------------------------------------------- parts on the heat sink
    t220, t126 = TO220(), TO126()
    to220_transistor(g, "Q15", X["Q15"], Y_BACK, Z_BODY, {"B": "b15" if sp else "d1", "C": "vp", "E": "e15"}, b,
                     bottom_pins=("C",), tab_plane=tp)
    to92(g, "QC", X["QC"], Y_BACK, Z_BODY, {"E": "d2", "B": "qc_b", "C": "d1"}, b, order=("E", "B", "C"))
    to126_transistor(g, "Q13", X["Q13"], Y_BACK, Z_BODY, {"E": "d1", "C": "vp", "B": "b13" if sp else "bp"}, b,
                     bottom_pins=("C",), tab_plane=tp)
    to220_resistor(g, "RS", X["RS"], 0.0, Z_BODY, ("out", "outi"), "hs", b, tab_plane=tp)
    to126_transistor(g, "Q14", X["Q14"], Y_BACK, Z_BODY, {"E": "d2", "C": "vn", "B": "b14" if sp else "bn"}, b,
                     bottom_pins=("C",), tab_plane=tp)
    to92(g, "QB", X["QB"], Y_BACK, Z_BODY, {"E": "bn", "B": "qb_b", "C": "bp"}, b, order=("E", "B", "C"))
    to220_transistor(g, "Q16", X["Q16"], Y_BACK, Z_BODY, {"B": "b16" if sp else "d2", "C": "vn", "E": "e16"}, b,
                     bottom_pins=("C",), tab_plane=tp)
    for ref, wd, hgt in (("Q15", t220.D, t220.E), ("Q13", t126.Wb, t126.Hb), ("Q14", t126.Wb, t126.Hb),
                         ("Q16", t220.D, t220.E)):
        x0 = X[ref]
        g.solid(f"{ref}_insulator", (x0 - wd / 2, x0 + wd / 2), (0.0, Y_BACK), (Z_BODY, Z_BODY + hgt),
                "dielectric", "insulator", label="insulator", part=ref)
    # QB's and QC's pins that continue on the bottom layer
    for ref, pin, net in (("QC", "E", "d2"), ("QB", "E", "bn"), ("QB", "C", "bp")):
        x, y = _xy(g, f"{ref}.{pin}")
        via(g, f"{ref}_{pin}_hole", x, y, net, b, drill=0.8, top=f"{ref}.{pin}", bottom=f"{ref}.{pin}_bot")
    # ---------------------------------------------------------------- rails (bottom strips)
    yr = -1.75
    _t(g, "vp_strip", [(14.0, yr), (X["Q15"], yr), (X["Q13"], yr), (41.0, yr)], W_RAIL, "vp", first="vp_feed",
       layer="bot")
    _t(g, "vn_strip", [(59.0, yr), (X["Q14"], yr), (X["Q16"], yr), (86.0, yr)], W_RAIL, "vn", last="vn_feed",
       layer="bot")
    for ref, net, strip_node in (("Q15", "vp", "vp_strip_1"), ("Q13", "vp", "vp_strip_2"),
                                 ("Q14", "vn", "vn_strip_1"), ("Q16", "vn", "vn_strip_2")):
        g.seg(f"{ref}_C_railstub", f"{ref}.C_bot", strip_node, 1.5, b.t_cu, net, kind="trace")
    # ---------------------------------------------------------------- collector decoupling (top)
    for ref, net, yc, yv in (("Q15", "vp", 6.0, 9.8), ("Q13", "vp", 5.4, 9.6), ("Q14", "vn", 5.4, 9.6),
                             ("Q16", "vn", 6.0, 9.8)):
        xc, yp = _xy(g, f"{ref}.C")
        cd = chip(g, f"C{ref[1:]}d", xc, yc, "y", "1210", (net, "gnd"), b, kind="capacitor")
        _t(g, f"{ref}_C_dec", [(xc, yp), _xy(g, cd["1"])], W_PWR, net, first=f"{ref}.C", last=cd["1"])
        _t(g, f"{ref}_C_gnd", [_xy(g, cd["2"]), (xc, yv)], W_PWR, "gnd", first=cd["2"], last=f"V{ref[1:]}d_top")
        gvia(f"V{ref[1:]}d", xc, yv)
    # ---------------------------------------------------------------- base stoppers and row D
    # Each stopper stands along y at its base pin.  The drivers' stoppers end where the node begins
    # (RX13.2, RX14.2); the output transistors' stoppers end at a via down to row D.  With
    # stopper_pads=False the pins connect directly, as a layout without the option would.
    xb13, yb13 = _xy(g, "Q13.B")
    xb14, yb14 = _xy(g, "Q14.B")
    if sp:
        rx13 = chip(g, "RX13", xb13, 4.4, "y", "0603", ("b13", "bp"), b)
        _t(g, "b13_tr", [(xb13, yb13), _xy(g, rx13["1"])], W_SIG, "b13", first="Q13.B", last=rx13["1"])
        rx14 = chip(g, "RX14", xb14, 4.4, "y", "0603", ("b14", "bn"), b)
        _t(g, "b14_tr", [(xb14, yb14), _xy(g, rx14["1"])], W_SIG, "b14", first="Q14.B", last=rx14["1"])
        bp0, bn0 = rx13["2"], rx14["2"]
        for ref, rx, net in (("Q15", "RX15", "d1"), ("Q16", "RX16", "d2")):
            xb, yb = _xy(g, f"{ref}.B")
            r = chip(g, rx, xb, 5.2, "y", "0603", (f"b{ref[1:]}", net), b)
            _t(g, f"b{ref[1:]}_tr", [(xb, yb), _xy(g, r["1"])], W_SIG, f"b{ref[1:]}", first=f"{ref}.B", last=r["1"])
            _t(g, f"{rx}_via_tr", [_xy(g, r["2"]), (xb, Y_D)], W_SIG, net, first=r["2"], last=f"V{rx}_top")
            via(g, f"V{rx}", xb, Y_D, net, b)
        d1_west, d2_east = "VRX15_bot", "VRX16_bot"
    else:
        # without stoppers: bp and bn begin at the drivers' base pins, the output bases drop to row D
        _t(g, "b13_tr", [(xb13, yb13), (xb13, 5.2)], W_SIG, "bp", first="Q13.B", last="bp_start")
        _t(g, "b14_tr", [(xb14, yb14), (xb14, 5.2)], W_SIG, "bn", first="Q14.B", last="bn_start")
        bp0, bn0 = "bp_start", "bn_start"
        for ref, net in (("Q15", "d1"), ("Q16", "d2")):
            xb, yb = _xy(g, f"{ref}.B")
            _t(g, f"b{ref[1:]}_tr", [(xb, yb), (xb, Y_D)], W_SIG, net, first=f"{ref}.B", last=f"V{ref}B_top")
            via(g, f"V{ref}B", xb, Y_D, net, b)
        d1_west, d2_east = "VQ15B_bot", "VQ16B_bot"
    # the drivers' emitters and QC's collector reach row D through the top layer and vias
    for ref, pin, net in (("Q13", "E", "d1"), ("Q14", "E", "d2"), ("QC", "C", "d1")):
        x, y = _xy(g, f"{ref}.{pin}")
        _t(g, f"{ref}_{pin}_dstub", [(x, y), (x, Y_D)], W_SIG, net, first=f"{ref}.{pin}", last=f"V{ref}{pin}_top")
        via(g, f"V{ref}{pin}", x, Y_D, net, b)
    # the drivers' link: RD and CDD midway between the drivers' emitters, between the vias Vd1, Vd2
    xe13, xe14 = _xy(g, "Q13.E")[0], _xy(g, "Q14.E")[0]
    x_link = 0.5 * (xe13 + xe14)
    x_vd1, x_vd2 = x_link - 2.3, x_link + 2.3
    via(g, "Vd1", x_vd1, Y_D, "d1", b)
    via(g, "Vd2", x_vd2, Y_D, "d2", b)
    xqc = _xy(g, "QC.C")[0]
    for name, a, c in (("d1row_a", d1_west, "VQCC_bot"), ("d1row_b", "VQCC_bot", "VQ13E_bot"),
                       ("d1row_c", "VQ13E_bot", "Vd1_bot")):
        _t(g, name, [_xy(g, a), _xy(g, c)], W_SIG, "d1", first=a, last=c, layer="bot")
    for name, a, c in (("d2row_a", "Vd2_bot", "VQ14E_bot"), ("d2row_b", "VQ14E_bot", d2_east)):
        _t(g, name, [_xy(g, a), _xy(g, c)], W_SIG, "d2", first=a, last=c, layer="bot")
    rd = chip(g, "RD", x_link, 5.3, "x", "0805", ("d1", "d2"), b)
    cdd = chip(g, "CDD", x_link, 8.4, "x", "1206", ("d1", "d2"), b, kind="capacitor")
    _t(g, "d1_top_a", [(x_vd1, Y_D), (x_vd1, 5.3)], W_SIG, "d1", first="Vd1_top", last="d1_top_j")
    _t(g, "d1_rd", [(x_vd1, 5.3), _xy(g, rd["1"])], W_SIG, "d1", first="d1_top_j", last=rd["1"])
    _t(g, "d1_cdd", [(x_vd1, Y_D), (x_vd1, 8.4), _xy(g, cdd["1"])], W_SIG, "d1", first="Vd1_top", last=cdd["1"])
    _t(g, "d2_top_a", [(x_vd2, Y_D), (x_vd2, 5.3)], W_SIG, "d2", first="Vd2_top", last="d2_top_j")
    _t(g, "d2_rd", [(x_vd2, 5.3), _xy(g, rd["2"])], W_SIG, "d2", first="d2_top_j", last=rd["2"])
    _t(g, "d2_cdd", [(x_vd2, Y_D), (x_vd2, 8.4), _xy(g, cdd["2"])], W_SIG, "d2", first="Vd2_top", last=cdd["2"])
    # ---------------------------------------------------------------- DC rows of QB and QC (bottom)
    # C1: QC's emitter to d2, up at the link's d2 side
    xqce = _xy(g, "QC.E")[0]
    _t(g, "qc_e_stub", [(xqce, _xy(g, "QC.E")[1]), (xqce, Y_C1)], W_DC, "d2", first="QC.E_bot", last="c1_w",
       layer="bot")
    _t(g, "c1row", [(xqce, Y_C1), (x_vd2, Y_C1)], W_DC, "d2", first="c1_w", last="Vc1_bot", layer="bot")
    via(g, "Vc1", x_vd2, Y_C1, "d2", b)
    _t(g, "c1_up", [(x_vd2, Y_C1), (x_vd2, 5.3)], W_DC, "d2", first="Vc1_top", last="d2_top_j")
    # C0: QB's emitter to bn, up beside RX14
    xqbe, yqb = _xy(g, "QB.E")
    x_c0 = xb14 - 1.4
    _t(g, "qb_e_stub", [(xqbe, yqb), (xqbe, Y_C0)], W_DC, "bn", first="QB.E_bot", last="c0_e", layer="bot")
    _t(g, "c0row", [(xqbe, Y_C0), (x_c0, Y_C0)], W_DC, "bn", first="c0_e", last="Vc0_bot", layer="bot")
    via(g, "Vc0", x_c0, Y_C0, "bn", b)
    _t(g, "c0_up", [(x_c0, Y_C0), (x_c0, 5.2), _xy(g, bn0)], W_DC, "bn", first="Vc0_top", last=bn0)
    # C2: QB's collector to bp, up beside RX13
    xqbc = _xy(g, "QB.C")[0]
    x_c2 = xb13 - 1.2
    _t(g, "qb_c_stub", [(xqbc, yqb), (xqbc, Y_C2)], W_DC, "bp", first="QB.C_bot", last="c2_e", layer="bot")
    _t(g, "c2row", [(xqbc, Y_C2), (x_c2, Y_C2)], W_DC, "bp", first="c2_e", last="Vc2_bot", layer="bot")
    via(g, "Vc2", x_c2, Y_C2, "bp", b)
    _t(g, "c2_up", [(x_c2, Y_C2), (x_c2, 5.2), _xy(g, bp0)], W_DC, "bp", first="Vc2_top", last=bp0)
    # ---------------------------------------------------------------- emitter resistors and outi
    # R_O at each output emitter, outi pad towards -x; equal runs on row O to the star midway
    xq15e, xq16e = _xy(g, "Q15.E")[0], _xy(g, "Q16.E")[0]
    ro1 = chip(g, "RO1", xq15e - 3.46, 4.6, "x", "2512", ("outi", "e15"), b)
    ro2 = chip(g, "RO2", xq16e - 3.46, 4.6, "x", "2512", ("outi", "e16"), b)
    xo1, xe1 = _xy(g, ro1["1"])[0], _xy(g, ro1["2"])[0]
    xo2, xe2 = _xy(g, ro2["1"])[0], _xy(g, ro2["2"])[0]
    x_star = 0.5 * (xo1 + xo2)
    _t(g, "e15_tr", [_xy(g, "Q15.E"), (xq15e, 4.6), (xe1, 4.6)], W_OUT, "e15", first="Q15.E", last=ro1["2"])
    _t(g, "e16_tr", [_xy(g, "Q16.E"), (xq16e, 4.6), (xe2, 4.6)], W_OUT, "e16", first="Q16.E", last=ro2["2"])
    _t(g, "outi_v1", [(xo1, 4.6), (xo1, Y_O)], W_OUT, "outi", first=ro1["1"], last="Vo1_top")
    via(g, "Vo1", xo1, Y_O, "outi", b)
    _t(g, "outi_v2", [(xo2, 4.6), (xo2, Y_O)], W_OUT, "outi", first=ro2["1"], last="Vo2_top")
    via(g, "Vo2", xo2, Y_O, "outi", b)
    _t(g, "outi_n", [(xo1, Y_O), (x_star, Y_O)], W_OUT, "outi", first="Vo1_bot", last="outi_star", layer="bot")
    _t(g, "outi_p", [(xo2, Y_O), (x_star, Y_O)], W_OUT, "outi", first="Vo2_bot", last="outi_star", layer="bot")
    via(g, "Vstar", x_star, Y_O, "outi", b, top="star_top", bottom="outi_star")
    xrs_i, yrs = _xy(g, "RS.2")              # R_S's outi lead
    _t(g, "outi_rs", [(x_star, Y_O), (xrs_i, Y_O), (xrs_i, yrs)], W_OUT, "outi", first="star_top", last="RS.2")
    # limiters: QL1 and QL2 flipped (base at +x) so that their bases reach the E side of R_O via R_L
    # and their emitters the outi side
    for k, (ro, xo, xe, ql_c) in enumerate(((ro1, xo1, xe1, "bp"), (ro2, xo2, xe2, "bn")), start=1):
        xr = _xy(g, ro["2"])[0] - 3.1                # R_O's centre
        ql = sot23(g, f"QL{k}", xr, 10.6, {"B": f"ql{k}_b", "E": "outi", "C": ql_c}, b, flip=True)
        rl = chip(g, f"RL{k}", xr + 2.6, 8.2, "y", "0603", (f"e1{4 + k}", f"ql{k}_b"), b)
        (xqb, yqb_), (xqe, yqe) = _xy(g, ql["B"]), _xy(g, ql["E"])
        xrl = xr + 2.6
        _t(g, f"rl{k}_e", [(xe, 4.6), (xrl, 4.6), _xy(g, rl["1"])], 0.5, f"e1{4 + k}", first=ro["2"], last=rl["1"])
        _t(g, f"rl{k}_b", [_xy(g, rl["2"]), (xrl, yqb_), (xqb, yqb_)], 0.5, f"ql{k}_b", first=rl["2"], last=ql["B"])
        _t(g, f"ql{k}_e", [(xqe, yqe), (xo, yqe), (xo, Y_O)], 0.5, "outi", first=ql["E"], last=f"Vo{k}_top")
        g.notes.append(f"QL{k}'s collector joins the node {ql_c} at y = 15 mm (trace bp_ql{k} or bn_ql{k}).")
    # ---------------------------------------------------------------- the node bp, bn
    # bp: from Q13's stopper to the VAS cascode's tap, with branches to QL1 and CC1; bn likewise
    for node, xs, x0_node, ql, cc_x, cc_gnd_x, cc_nets in (
            ("bp", xb13, bp0, "QL1", xb13 - 2.0, xb13 - 5.2, ("gnd", "bp")),
            ("bn", xb14, bn0, "QL2", xb14 + 2.0, xb14 + 5.2, ("bn", "gnd"))):
        _t(g, f"{node}_main", [_xy(g, x0_node), (xs, 15.0), (xs, 18.0), (xs, Y_VAS)], W_SIG, node, first=x0_node,
           last=f"{node}_src")
        xqlc, yqlc = _xy(g, f"{ql}.C")
        _t(g, f"{node}_{ql.lower()}", [(xqlc, yqlc), (xqlc, 15.0), (xs, 15.0)], 0.5, node, first=f"{ql}.C",
           last=f"{node}_main_1")
        cc = chip(g, f"CC{1 if node == 'bp' else 2}", cc_x, 18.0, "x", "1206", cc_nets, b, kind="capacitor")
        node_pad = cc["2"] if node == "bp" else cc["1"]
        gnd_pad = cc["1"] if node == "bp" else cc["2"]
        _t(g, f"{node}_cc", [(xs, 18.0), _xy(g, node_pad)], W_SIG, node, first=f"{node}_main_2", last=node_pad)
        _t(g, f"{node}_cc_gnd", [_xy(g, gnd_pad), (cc_gnd_x, 18.0)], W_SIG, "gnd", first=gnd_pad,
           last=f"Vcc{1 if node == 'bp' else 2}_top")
        gvia(f"Vcc{1 if node == 'bp' else 2}", cc_gnd_x, 18.0)
    # CB between the VAS taps, midway between the drivers' base pins
    x_cb = 0.5 * (xb13 + xb14)
    cb = chip(g, "CB", x_cb, Y_VAS, "x", "0805", ("bp", "bn"), b, kind="capacitor")
    _t(g, "cb_bp", [(xb13, Y_VAS), _xy(g, cb["1"])], W_SIG, "bp", first="bp_src", last=cb["1"])
    _t(g, "cb_bn", [_xy(g, cb["2"]), (xb14, Y_VAS)], W_SIG, "bn", first=cb["2"], last="bn_src")
    # ---------------------------------------------------------------- output: R_S to a vertical SMA
    xrs_o = _xy(g, "RS.1")[0]                 # R_S's out lead
    y_sma = 13.5
    _t(g, "out_tr", [(xrs_o, yrs), (xrs_o, y_sma)], W_OUT, "out", first="RS.1", last="out_pad")
    g.path("out_pin", [(xrs_o, y_sma, b.z_top), (xrs_o, y_sma, 9.0)], 1.27, 1.27, "out", first="out_pad",
           last="out_end", kind="pin")
    legs = [(xrs_o + dx, y_sma + dy) for dx in (-2.54, 2.54) for dy in (-2.54, 2.54)]
    for k, (xl, yl) in enumerate(legs, start=1):
        gvia(f"Vsma{k}", xl, yl, drill=1.0)
    g.path("out_shell", [(legs[0][0], legs[0][1], b.z_top), (legs[0][0], legs[0][1], 9.0)], 1.0, 1.0, "gnd",
           first="Vsma1_top", last="out_shell_end", kind="pin")
    g.solid("out_conn", (xrs_o - 3.175, xrs_o + 3.175), (y_sma - 3.175, y_sma + 3.175),
            (b.z_top + 1.5, b.z_top + 9.0), "conductor", "gnd", label="connector")
    # ---------------------------------------------------------------- feedback network and input
    # R_F from the star up the middle; it crosses CB's link between CB's pads
    rf1 = chip(g, "RF1", x_star, 12.0, "y", "1206", ("outi", "rf12"), b)
    rf2 = chip(g, "RF2", x_star, 18.0, "y", "1206", ("rf12", "rf23"), b)
    rf3 = chip(g, "RF3", x_cb, 29.0, "y", "1206", ("rf23", "inv"), b)
    _t(g, "rf_a", [(x_star, Y_O), _xy(g, rf1["1"])], W_SIG, "outi", first="star_top", last=rf1["1"])
    _t(g, "rf_b", [_xy(g, rf1["2"]), _xy(g, rf2["1"])], W_SIG, "rf12", first=rf1["2"], last=rf2["1"])
    _t(g, "rf_c", [_xy(g, rf2["2"]), (x_star, 21.0), (x_cb, 21.0), _xy(g, rf3["1"])], 0.3, "rf23", first=rf2["2"],
       last=rf3["1"])
    y_inv = 36.0
    _t(g, "inv_tr", [_xy(g, rf3["2"]), (x_cb, y_inv)], W_SIG, "inv", first=rf3["2"], last="inv_node")
    rg = chip(g, "RG", x_cb + 2.0, y_inv, "x", "0805", ("inv", "gnd"), b)
    _t(g, "rg_a", [(x_cb, y_inv), _xy(g, rg["1"])], W_SIG, "inv", first="inv_node", last=rg["1"])
    _t(g, "rg_gnd", [_xy(g, rg["2"]), (x_cb + 4.5, y_inv)], W_SIG, "gnd", first=rg["2"], last="Vrg_top")
    gvia("Vrg", x_cb + 4.5, y_inv)
    _t(g, "inv_out", [(x_cb, y_inv), (x_cb, 40.0)], W_SIG, "inv", first="inv_node", last="inv_end")
    # input connector at the left edge, R_TERM to ground, trace to the non-inverting input
    g.path("in_pin", [(-6.0, 50.0, b.z_top), (1.0, 50.0, b.z_top)], 1.27, b.t_cu, "in", first="in_end",
           last="in_pad", kind="pin")
    _t(g, "in_tr", [(1.0, 50.0), (8.0, 50.0), (x_cb - 4.0, 50.0), (x_cb - 4.0, 42.0)], W_SIG, "in", first="in_pad",
       last="ninv_end")
    rt = chip(g, "RTERM", 8.0, 52.0, "y", "0805", ("in", "gnd"), b)
    _t(g, "rt_a", [(8.0, 50.0), _xy(g, rt["1"])], W_SIG, "in", first="in_tr_1", last=rt["1"])
    _t(g, "rt_gnd", [_xy(g, rt["2"]), (8.0, 54.5)], W_SIG, "gnd", first=rt["2"], last="Vrt_top")
    gvia("Vrt", 8.0, 54.5)
    gvia("Vin_shell", 1.5, 53.5)
    g.path("in_shell", [(1.5, 53.5, b.z_top), (-6.0, 53.5, b.z_top)], 1.5, b.t_cu, "gnd", first="Vin_shell_top",
           last="in_shell_end", kind="pin")
    g.solid("in_conn", (-6.0, 0.0), (45.0, 56.0), (b.z_top + 1.5, b.z_top + 4.0), "conductor", "gnd",
            label="connector")
    # ---------------------------------------------------------------- the bottom pour
    contacts = {}
    for name, nd in g.nodes.items():
        if (name.endswith("_bot") and name.startswith("V") and abs(nd.p[2] - b.z_bot) < 1e-9
                and any(s.net == "gnd" and (s.n1 == name or s.n2 == name) for s in g.segments)):
            contacts[name] = (nd.p[0], nd.p[1])
    g.plane(Plane("pour", "z", b.z_bot, (0.5, 99.5), (POUR_Y0, 59.5), b.t_cu, pitch=1.5, net="gnd", contacts=contacts,
                  kind="pour"))
    if four:
        _inner_planes(g, b, plane_pitch)
    g.notes.append("Bias dividers (RB1, RB2, RCA, RCB) carry only DC and are not drawn.")
    g.notes.append("Traces end where the VAS cascodes (bp_src, bn_src), the inverting and non-inverting inputs "
                   "(inv_end, ninv_end), the rails' bulk capacitors (vp_feed, vn_feed) and the output load "
                   "(out_end, out_shell_end) connect.")
    return g


def _inner_planes(g: Geometry, b, pitch: float) -> None:
    """Ground planes on L2 and L3 of a four-layer board over the whole board, with a clearance hole
    around every via and lead that is not ground, and contacts where the ground vias end on L2."""
    holes, seen = [], set()
    for s in g.segments:
        if s.net == "gnd" or s.kind not in ("via",):
            continue
        p1 = g.nodes[s.n1].p
        key = (round(p1[0], 3), round(p1[1], 3))
        if key in seen:
            continue
        seen.add(key)
        r = ANTIPAD["via"]
        if "_hole" in s.name:
            r = ANTIPAD["TO-92"] if s.part.startswith(("QB", "QC")) else (
                ANTIPAD["TO-126"] if s.part.startswith(("Q13", "Q14")) else ANTIPAD["TO-220"])
        holes.append(("circle", key, r))
    # every through-hole lead passes the inner planes, whether or not its current continues below
    for ref, r in (("Q15", ANTIPAD["TO-220"]), ("Q16", ANTIPAD["TO-220"]), ("RS", ANTIPAD["TO-220"]),
                   ("Q13", ANTIPAD["TO-126"]), ("Q14", ANTIPAD["TO-126"]), ("QB", ANTIPAD["TO-92"]),
                   ("QC", ANTIPAD["TO-92"])):
        for pin in ("B", "C", "E", "1", "2"):
            nd = g.nodes.get(f"{ref}.{pin}")
            if nd is None:
                continue
            key = (round(nd.p[0], 3), round(nd.p[1], 3))
            if key not in seen:
                seen.add(key)
                holes.append(("circle", key, r))
    xo, yo = g.nodes["out_pad"].p[:2]
    holes.append(("circle", (round(xo, 3), round(yo, 3)), ANTIPAD["SMA"]))
    contacts2 = {n: (nd.p[0], nd.p[1]) for n, nd in g.nodes.items() if abs(nd.p[2] - b.z_l2) < 1e-9}
    g.plane(Plane("L2_gnd", "z", b.z_l2, (0.5, 99.5), (-4.5, 59.5), b.t_in, pitch, net="gnd", holes=holes,
                  contacts=contacts2, kind="pour", in_capacitance_model=False))
    g.plane(Plane("L3_gnd", "z", b.z_l3, (0.5, 99.5), (-4.5, 59.5), b.t_in, pitch, net="gnd", holes=holes,
                  contacts={}, kind="pour", in_capacitance_model=False))
