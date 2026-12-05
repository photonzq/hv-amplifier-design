"""Render PDF pages to PNG.

usage: python -I render.py <pdf> <outdir> <prefix> <dpi> [pages, 1-based, comma list or 'all']
"""
import sys
import os
import pymupdf

pdf, outdir, prefix, dpi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
sel = sys.argv[5] if len(sys.argv) > 5 else "all"
os.makedirs(outdir, exist_ok=True)
d = pymupdf.open(pdf)
print("page_count", d.page_count)
if sel == "all":
    pages = range(d.page_count)
else:
    pages = [int(s) - 1 for s in sel.split(",")]
for i in pages:
    pg = d[i]
    pix = pg.get_pixmap(dpi=dpi)
    fn = os.path.join(outdir, f"{prefix}_p{i + 1}_{dpi}.png")
    pix.save(fn)
    print(fn, pix.width, pix.height, "page rect", pg.rect)
