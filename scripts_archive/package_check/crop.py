"""Render a clip of one PDF page at high dpi.

usage: python -I crop.py <pdf> <page 1-based> <x0> <y0> <x1> <y1> (fractions of page width/height) <dpi> <outfile>
"""
import sys
import pymupdf

pdf = sys.argv[1]
page = int(sys.argv[2]) - 1
fx0, fy0, fx1, fy1 = (float(v) for v in sys.argv[3:7])
dpi = int(sys.argv[7])
out = sys.argv[8]
d = pymupdf.open(pdf)
pg = d[page]
r = pg.rect
clip = pymupdf.Rect(r.x0 + fx0 * r.width, r.y0 + fy0 * r.height, r.x0 + fx1 * r.width, r.y0 + fy1 * r.height)
pix = pg.get_pixmap(dpi=dpi, clip=clip)
pix.save(out)
print(out, pix.width, pix.height)
