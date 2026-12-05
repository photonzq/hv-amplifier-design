import sys
import pymupdf
# usage: render_clip.py <pdf> <page1based> <x0 y0 x1 y1 as fractions> <dpi> <out.png>
pdf = sys.argv[1]; pno = int(sys.argv[2]) - 1
fx0, fy0, fx1, fy1 = map(float, sys.argv[3:7]); dpi = int(sys.argv[7]); out = sys.argv[8]
d = pymupdf.open(pdf); pg = d[pno]; r = pg.rect
clip = pymupdf.Rect(r.x0 + fx0 * r.width, r.y0 + fy0 * r.height, r.x0 + fx1 * r.width, r.y0 + fy1 * r.height)
pg.get_pixmap(dpi=dpi, clip=clip).save(out)
print(out)
