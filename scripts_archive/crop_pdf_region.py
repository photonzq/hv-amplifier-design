"""Render a region of one PDF page at high resolution.
Usage: python -P -E crop_pdf_region.py <pdf> <page 1-based> <x0> <y0> <x1> <y1> <dpi> <out.png>
(x, y as fractions of the page width and height)"""
import sys

import pymupdf

pdf, page = sys.argv[1], int(sys.argv[2])
x0, y0, x1, y1 = (float(v) for v in sys.argv[3:7])
dpi, out = int(sys.argv[7]), sys.argv[8]
d = pymupdf.open(pdf)
p = d[page - 1]
r = p.rect
clip = pymupdf.Rect(r.x0 + x0 * r.width, r.y0 + y0 * r.height, r.x0 + x1 * r.width, r.y0 + y1 * r.height)
p.get_pixmap(dpi=dpi, clip=clip).save(out)
print("saved", out)
