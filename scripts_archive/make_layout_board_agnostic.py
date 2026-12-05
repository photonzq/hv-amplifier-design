"""One-off edit of parasitics/layout_two_layer.py: the builder takes the board as an argument
(Board for two layers, Board4 for four), so that the same placement and routing can be built on a
four-layer stack.  On a Board4, every ground via ends at the L2 plane, ground planes are added on L2
and L3 with clearance holes around every via and lead that is not ground, and the bottom pour's
contacts are limited to nodes on the bottom copper.  Every replacement must match exactly once.

Usage: python make_layout_board_agnostic.py <layout_two_layer.py> [--dry]
"""
import re
import sys
from pathlib import Path


def once(s, old, new, what):
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{what}: expected one match, found {n}")
    return s.replace(old, new)


def main(args):
    p = Path(args[0])
    s = p.read_text(encoding="utf-8")
    s = once(s, "from .packages import (TO126, TO220, Board, chip, sot23, to92, to126_transistor, to220_resistor,",
             "from .packages import (TO126, TO220, Board, Board4, chip, sot23, to92, to126_transistor, to220_resistor,",
             "import")
    s = once(s, '''def _t(g: Geometry, name: str, pts, w: float, net: str, first=None, last=None, layer="top"):
    """A trace on the top or bottom copper through the (x, y) points."""
    z = BOARD.z_top if layer == "top" else BOARD.z_bot
    return g.path(name, [(x, y, z) for x, y in pts], w, BOARD.t_cu, net, first=first, last=last, kind="trace")''',
             '''def _trace(g: Geometry, name: str, pts, w: float, net: str, first=None, last=None, layer="top", board=BOARD):
    """A trace on the top or bottom copper through the (x, y) points."""
    z = board.z_top if layer == "top" else board.z_bot
    return g.path(name, [(x, y, z) for x, y in pts], w, board.t_cu, net, first=first, last=last, kind="trace")


# clearance holes in the inner planes (radius), by the kind of hole: a via's 0.8 mm pad plus 0.2 mm,
# a lead's pad plus 0.2 mm
ANTIPAD = {"via": 0.6, "TO-220": 1.0, "TO-126": 0.9, "TO-92": 0.7, "SMA": 0.95}''',
             "trace helper")
    s = once(s, '''def build(stopper_pads: bool = True, heat_sink_face: bool = True, hs_pitch: float = 1.0,
          tab_planes: bool = True) -> Geometry:''',
             '''def build(stopper_pads: bool = True, heat_sink_face: bool = True, hs_pitch: float = 1.0,
          tab_planes: bool = True, board=BOARD, plane_pitch: float = 1.0) -> Geometry:''', "signature")
    s = once(s, '''    (packages.py), which the closed-form breakdown uses."""''',
             '''    (packages.py), which the closed-form breakdown uses.  ``board``: Board (two layers) or Board4
    (four layers: ground planes on L2 and L3 of node spacing ``plane_pitch``, every ground via ending at
    L2, the rest of the layout unchanged)."""''', "docstring")
    s = once(s, "    b = BOARD\n", '''    b = board
    four = isinstance(b, Board4)

    def _t(g_, name, pts, w, net, first=None, last=None, layer="top"):
        return _trace(g_, name, pts, w, net, first, last, layer, b)

    def gvia(name, x, y, **kw):
        """A ground via: to the bottom pour on two layers, into L2 on four."""
        return via(g, name, x, y, "gnd", b, bottom_z=(b.z_l2 if four else None), **kw)
''', "board variable")
    # ground vias through the helper
    n = 0
    for pat in (r'via\(g, (f"V\{ref\[1:\]\}d"), xc, yv, "gnd", b\)',
                r'via\(g, (f"Vcc\{1 if node == \'bp\' else 2\}"), cc_gnd_x, 18.0, "gnd", b\)',
                r'via\(g, (f"Vsma\{k\}"), xl, yl, "gnd", b, drill=1.0\)',
                r'via\(g, ("Vrg"), x_cb \+ 4.5, y_inv, "gnd", b\)',
                r'via\(g, ("Vrt"), 8.0, 54.5, "gnd", b\)',
                r'via\(g, ("Vin_shell"), 1.5, 53.5, "gnd", b\)'):
        m = list(re.finditer(pat, s))
        if len(m) != 1:
            raise SystemExit(f"ground via pattern {pat}: {len(m)} matches")
        old = m[0].group(0)
        name = m[0].group(1)
        args_ = old[old.index(name) + len(name):].rstrip(")")
        args_ = args_.replace(', "gnd", b', "")
        s = s.replace(old, f"gvia({name}{args_})")
        n += 1
    print(f"{n} ground vias now go through gvia()")
    # the bottom pour's contacts: only nodes on the bottom copper; the inner planes on a Board4
    s = once(s, '''        if name.endswith("_bot") and name.startswith("V") and any(s.net == "gnd" and (s.n1 == name or s.n2 == name)
                                                                  for s in g.segments):
            contacts[name] = (nd.p[0], nd.p[1])''',
             '''        if (name.endswith("_bot") and name.startswith("V") and abs(nd.p[2] - b.z_bot) < 1e-9
                and any(s.net == "gnd" and (s.n1 == name or s.n2 == name) for s in g.segments)):
            contacts[name] = (nd.p[0], nd.p[1])''', "pour contacts")
    s = once(s, '''    g.notes.append("Bias dividers (RB1, RB2, RCA, RCB) carry only DC and are not drawn.")''',
             '''    if four:
        _inner_planes(g, b, plane_pitch)
    g.notes.append("Bias dividers (RB1, RB2, RCA, RCB) carry only DC and are not drawn.")''', "inner planes call")
    s = s.rstrip("\n") + '''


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
    contacts2 = {n: (nd.p[0], nd.p[1]) for n, nd in g.nodes.items() if abs(nd.p[2] - b.z_l2) < 1e-9}
    g.plane(Plane("L2_gnd", "z", b.z_l2, (0.5, 99.5), (-4.5, 59.5), b.t_in, pitch, net="gnd", holes=holes,
                  contacts=contacts2, kind="pour", in_capacitance_model=False))
    g.plane(Plane("L3_gnd", "z", b.z_l3, (0.5, 99.5), (-4.5, 59.5), b.t_in, pitch, net="gnd", holes=holes,
                  contacts={}, kind="pour", in_capacitance_model=False))
'''
    if "--dry" in args:
        print("dry run: nothing written")
        return
    p.write_text(s, encoding="utf-8", newline="\\n" if False else "\n")
    print("written", p)


if __name__ == "__main__":
    main(sys.argv[1:])
