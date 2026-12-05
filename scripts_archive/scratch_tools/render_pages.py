"""Render chosen pages of PDFs to PNG for reading.  Usage:
python render_pages.py <out folder> <dpi> <pdf>:<page,page,...> [<pdf>:<pages> ...]   (pages 1-based)"""
import sys
from pathlib import Path

import pymupdf

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
dpi = int(sys.argv[2])
for arg in sys.argv[3:]:
    pdf, pages = arg.rsplit(":", 1)
    d = pymupdf.open(pdf)
    for p in pages.split(","):
        i = int(p) - 1
        name = out / f"{Path(pdf).stem[:40]}_p{p}.png"
        d[i].get_pixmap(dpi=dpi).save(str(name))
        print(name, "of", d.page_count)
