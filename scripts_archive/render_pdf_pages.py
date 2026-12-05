"""Render every page of a PDF to PNG at 160 dpi.  Usage: python -I render_pdf_pages.py <pdf> <out_dir>"""
import sys
from pathlib import Path

import pymupdf

pdf, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
d = pymupdf.open(pdf)
print(d.page_count, "pages")
for i in range(d.page_count):
    d[i].get_pixmap(dpi=160).save(out / f"p{i + 1}.png")
