"""Anchor positions of schemdraw's generic NFet/PFet at the schematics' shared scale (gate anchored
at 0,0), plain, reversed, flipped and rotated.  Used for the first MOSFET drawing; the symbols were
then replaced by NMos/PMos with the body diode (see probe_fet_symbols.py).

Usage: python probe_fet_geometry.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import schemdraw  # noqa: E402
import schemdraw.elements as elm  # noqa: E402
import schematic_style as ss  # noqa: E402

ss.configure()
print("schemdraw", schemdraw.__version__)
for name in ("NFet", "PFet"):
    for variant in ("plain", "reverse", "flip", "theta-90"):
        d = schemdraw.Drawing(show=False)
        e = getattr(elm, name)(bulk=False)
        if variant == "reverse":
            e = e.reverse()
        elif variant == "flip":
            e = e.flip()
        elif variant == "theta-90":
            e = e.theta(-90)
        e = e.scale(ss.BJT_SCALE)
        e = d.add(e.anchor("gate").at((0, 0)))
        a = {k: tuple(round(float(v), 4) for v in getattr(e, k)) for k in ("gate", "drain", "source", "center")}
        print(f"{name:5s} {variant:9s}", a)
