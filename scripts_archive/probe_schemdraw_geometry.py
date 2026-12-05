"""Prints where schemdraw puts the anchors of the transistor and op-amp symbols at the shared
scale of ../scripts/schematic_style.py (collector, base and emitter, plain and mirrored; the op
amp's inputs, output and supply-pin anchors vd/vs, plain and flipped) and the extents of the
supply, ground, resistor, capacitor and transistor symbols.  Used to lay out the design-C sheets
of ../scripts/make_schematics.py.

Usage: python probe_schemdraw_geometry.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import schemdraw.elements as elm  # noqa: E402

import schematic_style as ss  # noqa: E402


def r4(p):
    return tuple(round(v, 4) for v in p)


def main():
    ss.configure()
    S = ss.Sheet()
    for kind in ("npn", "pnp"):
        for mirror in (False, True):
            e = getattr(S, kind)((0.0, 0.0), mirror=mirror)
            print(kind, "mirrored" if mirror else "plain", "c", r4(e.collector), "b", r4(e.base),
                  "e", r4(e.emitter), "centre", r4(e.center))
    for flip in (False, True):
        e = elm.Opamp(leads=True).scale(ss.OPAMP_SCALE).right()
        if flip:
            e = e.flip()
        e = S.add(e.anchor("in1").at((0.0, 0.0)))
        print("op amp, flipped" if flip else "op amp",
              {k: r4(getattr(e, k)) for k in ("in1", "in2", "out", "vd", "vs", "center")})
    for cls, scale in ((elm.Vdd, 0.8), (elm.Vss, 0.8), (elm.Ground, ss.GND_SCALE)):
        print(cls.__name__, S.add(cls().at((0.0, 0.0)).scale(scale)).get_bbox())
    print("resistor, 1.6 long", S.add(elm.Resistor().endpoints((0, 0), (0, 1.6))).get_bbox())
    print("capacitor, 1.2 long", S.add(elm.Capacitor().endpoints((0, 0), (0, 1.2))).get_bbox())
    print("npn", S.add(elm.BjtNpn(circle=True).scale(ss.BJT_SCALE).anchor("base").at((0, 0))).get_bbox())


if __name__ == "__main__":
    main()
