import sys, pymupdf
# usage: render_clip.py <pdf> <out png> <page 1-based> <dpi> <x0 frac> <y0 frac> <x1 frac> <y1 frac>
pdf, out = sys.argv[1], sys.argv[2]
pno = int(sys.argv[3]) - 1
dpi = int(sys.argv[4])
fx0, fy0, fx1, fy1 = [float(v) for v in sys.argv[5:9]]
d = pymupdf.open(pdf)
p = d[pno]
r = p.rect
clip = pymupdf.Rect(r.x0 + fx0 * r.width, r.y0 + fy0 * r.height, r.x0 + fx1 * r.width, r.y0 + fy1 * r.height)
p.get_pixmap(dpi=dpi, clip=clip).save(out)
print(out, 'page', pno + 1, 'of', d.page_count)
