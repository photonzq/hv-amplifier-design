"""The reference two-layer layout of design A's output stage and of the loops that couple to its
input (the plan's Section 2), as a Geometry.

The board
---------
1.6 mm FR-4 with 35 um copper on both sides (packages.Board).  x runs along the heat sink, y into
the board, z up from the top surface of the dielectric.  The board spans 0 < x < 100 mm and
-5 < y < 60 mm; the heat sink's face is the plane y = 0, and the parts on it stand 4 mm above the
board with their leads straight down through it.

The top layer carries the parts, the signal traces and the decoupling.  The bottom layer is a
ground pour from y = 7.7 mm inwards, unbroken, and below the row of pins it carries five things
that would otherwise have to cross other connections on the top layer:
* the two rails, as 5.5 mm wide strips under the heat sink's overhang (y < 1 mm), joined to the
  collectors through their pins;
* the link d1 from the NPN driver's emitter (Q13) to the NPN output transistor's base (Q15) and
  on to the clamp QC, and the link d2 from the PNP driver's emitter (Q14) to the PNP output
  transistor's base (Q16) and back to QC, both on a row at y = 4.6 mm;
* the node outi between the two emitter resistors, on a row at y = 6.2 mm.
Every part's pins point down into the board in one row, so the base and emitter of each driver and
output transistor sit in a fixed order (pin 1 at +x), and some connection must cross another; the
rows under the pins carry those crossings without cutting the pour.

Parts on the heat sink (x of the centre): R_S 12, Q15 27, QB 48.5, Q13 42, QC 56, Q14 66, Q16 81
(QB to the right of Q13 so that its collector lies towards Q13's base and its emitter towards
Q14's base).  On the board: a 1210 decoupling capacitor at each collector pin with its own ground
via; the emitter resistors R_O1 and R_O2 (2512) at the output transistors' emitters with the
limiter transistors QL1 and QL2 (SOT-23) and their base resistors R_L1 and R_L2 (0603) tapping
the resistors' pads; RD (0805) and CDD (1206) between d1 and d2 near QC; CB (0805) between bp and
bn at QB; CC1 and CC2 (1206) from bp and bn to ground; R_F as three 1206 parts from outi to the
inverting input and R_G (0805) from there to ground; the output connector and its series path
through R_S; the input connector with R_TERM (0805).  The base stoppers (option ``stopper_pads``,
on by default): a 0603 at each driver's base pin, RX13 and RX14, in the trace to bp or bn, and a
0603 at each output transistor's base pin, RX15 and RX16, from the pin along +x to a via that drops
to the link row.  The VAS cascodes, the input stage and the
bias resistors are not drawn: the traces end where they would connect, and the netlist connects
them there.  Parts that carry only DC (the bias spreader's and the clamp's dividers) are left out.

For FastHenry, the heat sink's face is a plane of its own (option ``heat_sink_face``, kind 'heat
sink', net hs), and so are the TO-220s' tabs, the TO-126s' paddles and R_S's tab (packages.py), so
that the currents the loops induce in them are solved; the capacitance model keeps the solids.

Net names: vp, vn (rails), bp, bn (node), d1, d2 (drivers' emitters), b13, b14, b15, b16 (the
transistors' base pins, between pin and stopper), e15, e16 (output emitters before R_O), outi, out
(output connector), inv, ninv (amplifier inputs), in (input connector),
gnd (pour and ground pads), hs (heat sink, insulated from the tabs except R_S's, whose tab is
isolated from its element by construction and mounted directly).
"""
from __future__ import annotations

from .geometry import Geometry, Plane
from .packages import (TO126, TO220, Board, chip, pad, sot23, to92, to126_transistor, to220_resistor,
                       to220_transistor, via)

BOARD = Board()
Y_BACK = 0.15          # insulating pad between the heat sink's face (y = 0) and each tab
Z_BODY = 4.0           # the parts on the heat sink stand 4 mm above the board
W_SIG = 0.8            # signal trace width
W_PWR = 1.5            # rail and decoupling traces
W_OUT = 1.0            # outi and output traces
POUR_Y0 = 7.7          # the bottom pour starts here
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


def _t(g: Geometry, name: str, pts, w: float, net: str, first=None, last=None, layer="top"):
    """A trace on the top or bottom copper through the (x, y) points."""
    z = BOARD.z_top if layer == "top" else BOARD.z_bot
    return g.path(name, [(x, y, z) for x, y in pts], w, BOARD.t_cu, net, first=first, last=last, kind="trace")


def build(stopper_pads: bool = True, heat_sink_face: bool = True, hs_pitch: float = 1.0,
          tab_planes: bool = True) -> Geometry:
    """The layout as a Geometry.  ``stopper_pads``: the base stoppers' pads (module docstring).
    ``heat_sink_face``: the heat sink's face as a FastHenry plane of node spacing ``hs_pitch``
    (mm); the solid that the capacitance model uses is always there.  ``tab_planes``: the tabs and
    paddles as FastHenry planes, or (False) as the single strip from the collector strap to the die
    (packages.py), which the closed-form breakdown uses."""
    g = Geometry("reference two-layer layout, design A output stage")
    b = BOARD
    # ---------------------------------------------------------------- heat sink, board, insulators
    g.solid("heat_sink", (2.0, 98.0), (-25.0, 0.0), (0.5, 45.0), "conductor", "hs", label="heat sink")
    if heat_sink_face:
        g.plane(Plane("hs_face", "y", -HS_FACE_T / 2, (2.0, 98.0), (0.5, 45.0), HS_FACE_T, hs_pitch, net="hs",
                      sigma=SIGMA_HS, nhinc=HS_NHINC, rh=HS_RH, kind="heat sink", in_capacitance_model=False))
    g.solid("board", (0.0, 100.0), (-5.0, 60.0), (-b.h_d, 0.0), "dielectric", "FR4", label="board")
    # ---------------------------------------------------------------- parts on the heat sink
    t220, t126 = TO220(), TO126()
    sp = stopper_pads
    tp = tab_planes
    rs = to220_resistor(g, "RS", 12.0, 0.0, Z_BODY, ("outi", "out"), "hs", b, tab_plane=tp)
    q15 = to220_transistor(g, "Q15", 27.0, Y_BACK, Z_BODY, {"B": "b15" if sp else "d1", "C": "vp", "E": "e15"}, b,
                           bottom_pins=("C",) if sp else ("B", "C"), tab_plane=tp)
    q13 = to126_transistor(g, "Q13", 42.0, Y_BACK, Z_BODY, {"E": "d1", "C": "vp", "B": "b13" if sp else "bp"}, b,
                           bottom_pins=("E", "C"), tab_plane=tp)
    # QB and QC with their flat faces against the heat sink, level with the tabs' backs
    qb = to92(g, "QB", 48.5, Y_BACK, Z_BODY, {"C": "bp", "B": "qb_b", "E": "bn"}, b, order=("C", "B", "E"))
    qc = to92(g, "QC", 56.0, Y_BACK, Z_BODY, {"C": "d1", "B": "qc_b", "E": "d2"}, b, order=("C", "B", "E"))
    q14 = to126_transistor(g, "Q14", 66.0, Y_BACK, Z_BODY, {"E": "d2", "C": "vn", "B": "b14" if sp else "bn"}, b,
                           bottom_pins=("E", "C"), tab_plane=tp)
    q16 = to220_transistor(g, "Q16", 81.0, Y_BACK, Z_BODY, {"B": "b16" if sp else "d2", "C": "vn", "E": "e16"}, b,
                           bottom_pins=("C",) if sp else ("B", "C"), tab_plane=tp)
    for ref, x0, wd, hgt in (("Q15", 27.0, t220.D, t220.E), ("Q13", 42.0, t126.Wb, t126.Hb),
                             ("Q14", 66.0, t126.Wb, t126.Hb), ("Q16", 81.0, t220.D, t220.E)):
        g.solid(f"{ref}_insulator", (x0 - wd / 2, x0 + wd / 2), (0.0, Y_BACK), (Z_BODY, Z_BODY + hgt),
                "dielectric", "insulator", label="insulator", part=ref)
    # QB and QC: through-hole TO-92s, bottom pads where they join the bottom rows
    for ref, pins in (("QC", ("C", "E")),):
        for pin in pins:
            x, y = _xy(g, f"{ref}.{pin}")
            via(g, f"{ref}_{pin}_hole", x, y, {"C": "d1", "E": "d2"}[pin], b, drill=0.8,
                top=f"{ref}.{pin}", bottom=f"{ref}.{pin}_bot")
    # ---------------------------------------------------------------- rails (bottom strips)
    _t(g, "vp_strip", [(20.0, -1.75), (27.0, -1.75), (42.0, -1.75), (47.0, -1.75)], 5.5, "vp",
       first="vp_feed", layer="bot")
    _t(g, "vn_strip", [(61.0, -1.75), (66.0, -1.75), (81.0, -1.75), (88.0, -1.75)], 5.5, "vn",
       last="vn_feed", layer="bot")
    for ref, net, strip_node in (("Q15", "vp", "vp_strip_1"), ("Q13", "vp", "vp_strip_2"),
                                 ("Q14", "vn", "vn_strip_1"), ("Q16", "vn", "vn_strip_2")):
        p = g.nodes[f"{ref}.C_bot"].p
        g.seg(f"{ref}_C_railstub", f"{ref}.C_bot", strip_node, 1.5, b.t_cu, net, kind="trace")
    # ---------------------------------------------------------------- collector decoupling (top)
    for ref, net, yc, yv in (("Q15", "vp", 6.0, 9.0), ("Q13", "vp", 5.4, 8.6), ("Q14", "vn", 5.4, 8.6),
                             ("Q16", "vn", 6.0, 9.0)):
        xc, yp = g.nodes[f"{ref}.C"].p[0], g.nodes[f"{ref}.C"].p[1]
        cd = chip(g, f"C{ref[1:]}d", xc, yc, "y", "1210", (net, "gnd"), b, kind="capacitor")
        _t(g, f"{ref}_C_dec", [(xc, yp), _xy(g, cd["1"])], W_PWR, net, first=f"{ref}.C", last=cd["1"])
        _t(g, f"{ref}_C_gnd", [_xy(g, cd["2"]), (xc, yv)], W_PWR, "gnd", first=cd["2"], last=f"V{ref[1:]}d_top")
        via(g, f"V{ref[1:]}d", xc, yv, "gnd", b)
    # ---------------------------------------------------------------- base stoppers (option)
    # A 0603 at each driver's base pin, in the trace from the pin to the node bp or bn, and one at
    # each output transistor's base pin, from the pin along +x to a via that joins the link row d1
    # or d2 on the bottom.  The pads are always fitted in the reference layout; the netlist makes the
    # part a resistor or a 0 ohm link.  With stopper_pads=False the pins connect directly, as a
    # layout without the option would.
    x_d1row0, x_d2row1 = 29.54, 83.54                  # where the link rows start and end
    if sp:
        ybp = _xy(g, "Q13.B")[1]
        rx13 = chip(g, "RX13", 39.71, ybp + 2.3375, "y", "0603", ("b13", "bp"), b)
        _t(g, "b13_tr", [_xy(g, "Q13.B"), _xy(g, rx13["1"])], W_SIG, "b13", first="Q13.B", last=rx13["1"])
        rx14 = chip(g, "RX14", 63.71, ybp + 2.3375, "y", "0603", ("b14", "bn"), b)
        _t(g, "b14_tr", [_xy(g, "Q14.B"), _xy(g, rx14["1"])], W_SIG, "b14", first="Q14.B", last=rx14["1"])
        for ref, rx, xc, xv, net in (("Q15", "RX15", 32.1, 34.2, "d1"), ("Q16", "RX16", 86.1, 88.2, "d2")):
            xb, yb = _xy(g, f"{ref}.B")
            r = chip(g, rx, xc, yb, "x", "0603", (f"b{ref[1:]}", net), b)
            _t(g, f"b{ref[1:]}_tr", [(xb, yb), _xy(g, r["1"])], W_SIG, f"b{ref[1:]}", first=f"{ref}.B", last=r["1"])
            _t(g, f"{rx}_via_tr", [_xy(g, r["2"]), (xv, yb)], W_SIG, net, first=r["2"], last=f"V{rx}_top")
            via(g, f"V{rx}", xv, yb, net, b)
            _t(g, f"{rx}_row_stub", [(xv, yb), (xv, 4.6)], W_SIG, net, first=f"V{rx}_bot", last=f"{net}row_{ref}",
               layer="bot")
        x_d1row0, x_d2row1 = 34.2, 88.2
    # ---------------------------------------------------------------- d1 and d2 rows (bottom)
    for ref, pin in ((("Q13", "E"), ("QC", "C")) if sp else (("Q15", "B"), ("Q13", "E"), ("QC", "C"))):
        p = g.nodes[f"{ref}.{pin}_bot"].p
        _t(g, f"{ref}_{pin}_d1stub", [(p[0], p[1]), (p[0], 4.6)], W_SIG, "d1", first=f"{ref}.{pin}_bot",
           last=f"d1row_{ref}", layer="bot")
    _t(g, "d1row_a", [(x_d1row0, 4.6), (44.29, 4.6)], W_SIG, "d1", first="d1row_Q15", last="d1row_Q13", layer="bot")
    _t(g, "d1row_b", [(44.29, 4.6), (53.0, 4.6)], W_SIG, "d1", first="d1row_Q13", last="d1row_via", layer="bot")
    _t(g, "d1row_c", [(53.0, 4.6), (54.73, 4.6)], W_SIG, "d1", first="d1row_via", last="d1row_QC", layer="bot")
    for ref, pin in ((("QC", "E"), ("Q14", "E")) if sp else (("QC", "E"), ("Q14", "E"), ("Q16", "B"))):
        p = g.nodes[f"{ref}.{pin}_bot"].p
        _t(g, f"{ref}_{pin}_d2stub", [(p[0], p[1]), (p[0], 4.6)], W_SIG, "d2", first=f"{ref}.{pin}_bot",
           last=f"d2row_{ref}", layer="bot")
    _t(g, "d2row_a", [(57.27, 4.6), (58.5, 4.6)], W_SIG, "d2", first="d2row_QC", last="d2row_via", layer="bot")
    _t(g, "d2row_b", [(58.5, 4.6), (68.29, 4.6)], W_SIG, "d2", first="d2row_via", last="d2row_Q14", layer="bot")
    _t(g, "d2row_c", [(68.29, 4.6), (x_d2row1, 4.6)], W_SIG, "d2", first="d2row_Q14", last="d2row_Q16", layer="bot")
    via(g, "Vd1", 53.0, 4.6, "d1", b, top="Vd1_top", bottom="d1row_via")
    via(g, "Vd2", 58.5, 4.6, "d2", b, top="Vd2_top", bottom="d2row_via")
    # RD and CDD on top between the two vias
    rd = chip(g, "RD", 55.75, 6.5, "x", "0805", ("d1", "d2"), b)
    cdd = chip(g, "CDD", 55.75, 8.6, "x", "1206", ("d1", "d2"), b, kind="capacitor")
    _t(g, "d1_top_a", [(53.0, 4.6), (53.0, 6.5)], W_SIG, "d1", first="Vd1_top", last="d1_top_j")
    _t(g, "d1_rd", [(53.0, 6.5), (54.80, 6.5)], W_SIG, "d1", first="d1_top_j", last=rd["1"])
    _t(g, "d1_top_b", [(53.0, 6.5), (53.0, 8.6), (54.30, 8.6)], W_SIG, "d1", first="d1_top_j", last=cdd["1"])
    _t(g, "d2_top_a", [(58.5, 4.6), (58.5, 6.5)], W_SIG, "d2", first="Vd2_top", last="d2_top_j")
    _t(g, "d2_rd", [(58.5, 6.5), (56.70, 6.5)], W_SIG, "d2", first="d2_top_j", last=rd["2"])
    _t(g, "d2_top_b", [(58.5, 6.5), (58.5, 8.6), (57.20, 8.6)], W_SIG, "d2", first="d2_top_j", last=cdd["2"])
    # ---------------------------------------------------------------- emitter resistors and outi
    ro1 = chip(g, "RO1", 21.0, 4.6, "x", "2512", ("outi", "e15"), b)
    ro2 = chip(g, "RO2", 75.0, 4.6, "x", "2512", ("outi", "e16"), b)
    xo1, xe1 = _xy(g, ro1["1"])[0], _xy(g, ro1["2"])[0]     # R_O1 pads: outi side, emitter side
    xo2, xe2 = _xy(g, ro2["1"])[0], _xy(g, ro2["2"])[0]
    xq15e, xq16e = _xy(g, "Q15.E")[0], _xy(g, "Q16.E")[0]
    _t(g, "e15_tr", [_xy(g, "Q15.E"), (xq15e, 4.6), (xe1, 4.6)], W_OUT, "e15", first="Q15.E", last=ro1["2"])
    _t(g, "e16_tr", [_xy(g, "Q16.E"), (xq16e, 4.6), (xe2, 4.6)], W_OUT, "e16", first="Q16.E", last=ro2["2"])
    # outi on top at the left: R_O1 -> junction -> R_S, the R_F string and the via to the bottom row
    _t(g, "outi_a", [(xo1, 4.6), (16.0, 4.6)], W_OUT, "outi", first=ro1["1"], last="outi_j")
    yrs = g.nodes["RS.1"].p[1]          # R_S stands directly on the heat sink (no insulating pad)
    _t(g, "outi_rs", [(16.0, 4.6), (14.54, 4.6), (14.54, yrs)], W_OUT, "outi", first="outi_j", last="RS.1")
    _t(g, "outi_v1", [(xo1, 4.6), (xo1, 6.2)], W_OUT, "outi", first=ro1["1"], last="Vo1_top")
    via(g, "Vo1", xo1, 6.2, "outi", b, top="Vo1_top", bottom="outirow_1")
    _t(g, "outi_row", [(xo1, 6.2), (xo2, 6.2)], W_OUT, "outi", first="outirow_1", last="outirow_2", layer="bot")
    via(g, "Vo2", xo2, 6.2, "outi", b, top="Vo2_top", bottom="outirow_2")
    _t(g, "outi_v2", [(xo2, 6.2), (xo2, 4.6)], W_OUT, "outi", first="Vo2_top", last=ro2["1"])
    # limiters: QL1 and QL2 flipped (base at +x) so that their bases reach the E side of R_O via R_L
    # and their emitters the outi side
    ql1 = sot23(g, "QL1", 21.0, 9.6, {"B": "ql1_b", "E": "outi", "C": "bp"}, b, flip=True)
    rl1 = chip(g, "RL1", 23.6, 7.6, "y", "0603", ("e15", "ql1_b"), b)
    (xb1, yb1), (xl1, yl1) = _xy(g, ql1["B"]), _xy(g, ql1["E"])
    _t(g, "rl1_e15", [(xe1, 4.6), (23.6, 4.6), (23.6, 6.8)], 0.5, "e15", first=ro1["2"], last=rl1["1"])
    _t(g, "rl1_b", [(23.6, 8.4), (23.6, yb1), (xb1, yb1)], 0.5, "ql1_b", first=rl1["2"], last=ql1["B"])
    _t(g, "ql1_e", [(xl1, yl1), (xo1, yl1), (xo1, 6.2)], 0.5, "outi", first=ql1["E"], last="Vo1_top")
    ql2 = sot23(g, "QL2", 75.0, 9.6, {"B": "ql2_b", "E": "outi", "C": "bn"}, b, flip=True)
    rl2 = chip(g, "RL2", 77.6, 7.6, "y", "0603", ("e16", "ql2_b"), b)
    (xb2, yb2), (xl2, yl2) = _xy(g, ql2["B"]), _xy(g, ql2["E"])
    _t(g, "rl2_e16", [(xe2, 4.6), (77.6, 4.6), (77.6, 6.8)], 0.5, "e16", first=ro2["2"], last=rl2["1"])
    _t(g, "rl2_b", [(77.6, 8.4), (77.6, yb2), (xb2, yb2)], 0.5, "ql2_b", first=rl2["2"], last=ql2["B"])
    _t(g, "ql2_e", [(xl2, yl2), (xo2, yl2), (xo2, 6.2)], 0.5, "outi", first=ql2["E"], last="Vo2_top")
    # ---------------------------------------------------------------- the node bp, bn
    # bp: Q13's base up to where the VAS cascode Q11 would connect, with branches to QB, QL1 and CC1
    bp0 = rx13["2"] if sp else "Q13.B"
    _t(g, "bp_main", [_xy(g, bp0), (39.71, 11.0), (39.71, 15.0), (39.71, 18.0), (39.71, 24.0)], W_SIG, "bp",
       first=bp0, last="bp_src")
    _t(g, "bp_qb", [_xy(g, "QB.C"), (47.23, 9.5), (47.23, 11.0), (39.71, 11.0)], W_SIG, "bp", first="QB.C",
       last="bp_main_1")
    _t(g, "bp_ql1", [_xy(g, ql1["C"]), (21.0, 15.0), (39.71, 15.0)], 0.5, "bp", first=ql1["C"], last="bp_main_2")
    cc1 = chip(g, "CC1", 37.7, 18.0, "x", "1206", ("gnd", "bp"), b, kind="capacitor")
    _t(g, "bp_cc1", [(39.71, 18.0), (39.15, 18.0)], W_SIG, "bp", first="bp_main_3", last=cc1["2"])
    _t(g, "cc1_gnd", [(36.25, 18.0), (34.5, 18.0)], W_SIG, "gnd", first=cc1["1"], last="Vcc1_top")
    via(g, "Vcc1", 34.5, 18.0, "gnd", b)
    # bn: Q14's base up to where Q12 would connect, with branches to QB, QL2 and CC2
    bn0 = rx14["2"] if sp else "Q14.B"
    _t(g, "bn_main", [_xy(g, bn0), (63.71, 13.0), (63.71, 15.0), (63.71, 18.0), (63.71, 24.0)], W_SIG, "bn",
       first=bn0, last="bn_src")
    _t(g, "bn_qb", [_xy(g, "QB.E"), (49.77, 9.5), (49.77, 13.0), (63.71, 13.0)], W_SIG, "bn", first="QB.E",
       last="bn_main_1")
    _t(g, "bn_ql2", [_xy(g, ql2["C"]), (75.0, 15.0), (63.71, 15.0)], 0.5, "bn", first=ql2["C"], last="bn_main_2")
    cc2 = chip(g, "CC2", 65.7, 18.0, "x", "1206", ("bn", "gnd"), b, kind="capacitor")
    _t(g, "bn_cc2", [(63.71, 18.0), (64.25, 18.0)], W_SIG, "bn", first="bn_main_3", last=cc2["1"])
    _t(g, "cc2_gnd", [(67.15, 18.0), (68.5, 18.0)], W_SIG, "gnd", first=cc2["2"], last="Vcc2_top")
    via(g, "Vcc2", 68.5, 18.0, "gnd", b)
    # CB between the bp and bn branches at QB
    cb = chip(g, "CB", 48.5, 9.5, "x", "0805", ("bp", "bn"), b, kind="capacitor")
    _t(g, "cb_bp", [(47.23, 9.5), (47.55, 9.5)], W_SIG, "bp", first="bp_qb_1", last=cb["1"])
    _t(g, "cb_bn", [(49.77, 9.5), (49.45, 9.5)], W_SIG, "bn", first="bn_qb_1", last=cb["2"])
    # ---------------------------------------------------------------- feedback network and input
    rf1 = chip(g, "RF1", 16.0, 10.0, "y", "1206", ("outi", "rf12"), b)
    rf2 = chip(g, "RF2", 16.0, 20.0, "y", "1206", ("rf12", "rf23"), b)
    rf3 = chip(g, "RF3", 16.0, 30.0, "y", "1206", ("rf23", "inv"), b)
    _t(g, "rf_a", [(16.0, 4.6), (16.0, 8.55)], W_SIG, "outi", first="outi_j", last=rf1["1"])
    _t(g, "rf_b", [(16.0, 11.45), (16.0, 18.55)], W_SIG, "rf12", first=rf1["2"], last=rf2["1"])
    _t(g, "rf_c", [(16.0, 21.45), (16.0, 28.55)], W_SIG, "rf23", first=rf2["2"], last=rf3["1"])
    _t(g, "inv_tr", [(16.0, 31.45), (16.0, 40.0)], W_SIG, "inv", first=rf3["2"], last="inv_node")
    rg = chip(g, "RG", 18.0, 40.0, "x", "0805", ("inv", "gnd"), b)
    _t(g, "rg_a", [(16.0, 40.0), (17.05, 40.0)], W_SIG, "inv", first="inv_node", last=rg["1"])
    _t(g, "rg_gnd", [(18.95, 40.0), (20.5, 40.0)], W_SIG, "gnd", first=rg["2"], last="Vrg_top")
    via(g, "Vrg", 20.5, 40.0, "gnd", b)
    _t(g, "inv_out", [(16.0, 40.0), (16.0, 44.0)], W_SIG, "inv", first="inv_node", last="inv_end")
    # output: R_S's second lead to the connector at the left edge, the connector's centre and shell
    _t(g, "out_tr", [(9.46, yrs), (9.46, 5.0), (1.0, 5.0)], W_OUT, "out", first="RS.2", last="out_pad")
    g.path("out_pin", [(1.0, 5.0, b.z_top), (-6.0, 5.0, b.z_top)], 1.27, b.t_cu, "out", first="out_pad",
           last="out_end", kind="pin")
    via(g, "Vout_shell", 1.5, 8.5, "gnd", b)
    g.path("out_shell", [(1.5, 8.5, b.z_top), (-6.0, 8.5, b.z_top)], 1.5, b.t_cu, "gnd", first="Vout_shell_top",
           last="out_shell_end", kind="pin")
    g.solid("out_conn", (-6.0, 0.0), (2.0, 11.0), (b.z_top + 1.5, b.z_top + 4.0), "conductor", "gnd",
            label="connector")
    # input connector at the left edge, R_TERM to ground, trace to the non-inverting input
    g.path("in_pin", [(-6.0, 50.0, b.z_top), (1.0, 50.0, b.z_top)], 1.27, b.t_cu, "in", first="in_end",
           last="in_pad", kind="pin")
    _t(g, "in_tr", [(1.0, 50.0), (8.0, 50.0), (20.0, 50.0)], W_SIG, "in", first="in_pad", last="ninv_end")
    rt = chip(g, "RTERM", 8.0, 52.0, "y", "0805", ("in", "gnd"), b)
    _t(g, "rt_a", [(8.0, 50.0), (8.0, 51.05)], W_SIG, "in", first="in_tr_1", last=rt["1"])
    _t(g, "rt_gnd", [(8.0, 52.95), (8.0, 54.5)], W_SIG, "gnd", first=rt["2"], last="Vrt_top")
    via(g, "Vrt", 8.0, 54.5, "gnd", b)
    via(g, "Vin_shell", 1.5, 53.5, "gnd", b)
    g.path("in_shell", [(1.5, 53.5, b.z_top), (-6.0, 53.5, b.z_top)], 1.5, b.t_cu, "gnd", first="Vin_shell_top",
           last="in_shell_end", kind="pin")
    g.solid("in_conn", (-6.0, 0.0), (45.0, 56.0), (b.z_top + 1.5, b.z_top + 4.0), "conductor", "gnd",
            label="connector")
    # ---------------------------------------------------------------- the bottom pour
    contacts = {}
    for name, nd in g.nodes.items():
        if name.endswith("_bot") and name.startswith("V") and any(s.net == "gnd" and (s.n1 == name or s.n2 == name)
                                                                  for s in g.segments):
            contacts[name] = (nd.p[0], nd.p[1])
    g.plane(Plane("pour", "z", b.z_bot, (0.5, 99.5), (POUR_Y0, 59.5), b.t_cu, pitch=1.5, net="gnd", contacts=contacts,
                  kind="pour"))
    g.notes.append("Bias dividers (RB1, RB2, RCA, RCB) carry only DC and are not drawn.")
    g.notes.append("Traces end where the VAS cascodes (bp_src, bn_src), the inverting and non-inverting inputs "
                   "(inv_end, ninv_end), the rails' bulk capacitors (vp_feed, vn_feed) and the output load "
                   "(out_end, out_shell_end) connect.")
    return g
