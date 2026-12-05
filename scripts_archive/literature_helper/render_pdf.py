import sys, os
import pymupdf
# usage: render_pdf.py <pdf> <outdir> <prefix> [dpi] [first] [last]
pdf, outdir, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 160
d = pymupdf.open(pdf)
first = int(sys.argv[5]) if len(sys.argv) > 5 else 1
last = int(sys.argv[6]) if len(sys.argv) > 6 else d.page_count
print(pdf, 'pages', d.page_count)
for i in range(first - 1, min(last, d.page_count)):
    out = os.path.join(outdir, f"{prefix}_p{i+1}.png")
    d[i].get_pixmap(dpi=dpi).save(out)
    print(out)
