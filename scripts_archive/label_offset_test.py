"""Measures where a text label lands relative to its anchor in the schematics: draws a cross of
lines through the anchor, places a label with a given alignment, renders it, and reports the
offset of the ink from the anchor in drawing units (0.30 in per unit, 600 dpi).

Before the fix, schemdraw placed every label 0.1 units right of and above its anchor (the
bounding-box default of an empty Label element), and the offset turned with the drawing's last
direction.  make_schematics.Sch.text cancels it; this script shows the residual (within 0.03
units vertically, the glyphs' side bearing horizontally).

Usage: python label_offset_test.py <scripts folder> <output stem>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, sys.argv[1])
import make_schematics as M      # noqa: E402
import schematic_style as ss     # noqa: E402

PX_PER_UNIT = 600 * 0.30


def main():
    ss.configure()
    out = sys.argv[2]
    for txt, ha, va in (("100 Ω", "left", "center"), ("Q2\n2N3904", "right", "center"),
                        ("RS\n47 Ω", "center", "bottom"), ("RS\n47 Ω", "center", "top")):
        S = M.Sch("t")
        S.line((-3, 0), (3, 0))
        S.line((0, -2), (0, 2))
        x = {"left": 0.2, "right": -0.2, "center": 1.5}[ha]
        S.text((x, 0), txt, ha=ha, va=va)
        S.save(Path(out))
        im = np.asarray(Image.open(out + ".png").convert("L")) < 128
        row = int(np.argmax(im.sum(axis=1)))
        col = int(np.argmax(im.sum(axis=0)))
        t = im.copy()
        t[row - 8: row + 9, :] = False
        t[:, col - 8: col + 9] = False
        r = np.nonzero(t.any(axis=1))[0]
        c = np.nonzero(t.any(axis=0))[0]
        u = lambda px: px / PX_PER_UNIT
        if va == "center":
            v = f"ink centre {u(row - 0.5 * (r.min() + r.max())):+.3f} above the anchor"
        elif va == "bottom":
            v = f"ink bottom {u(row - r.max()):+.3f} above the anchor"
        else:
            v = f"ink top {u(r.min() - row):+.3f} below the anchor"
        if ha == "left":
            h = f"left edge {u(c.min() - col):+.3f} (anchor +0.200)"
        elif ha == "right":
            h = f"right edge {u(c.max() - col):+.3f} (anchor -0.200)"
        else:
            h = f"centre x {u(0.5 * (c.min() + c.max()) - col):+.3f} (anchor +1.500)"
        print(f"{ascii(txt):16s} ha={ha:6s} va={va:6s} {v}; {h}")


if __name__ == "__main__":
    main()
