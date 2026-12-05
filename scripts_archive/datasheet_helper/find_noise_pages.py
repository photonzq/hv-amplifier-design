"""Locate the pages that mention current noise in downloaded PDFs and render them to PNG.
Usage: python find_noise_pages.py <out_dir> <pdf> [<pdf> ...]"""
import sys
from pathlib import Path

import pymupdf

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for p in sys.argv[2:]:
    d = pymupdf.open(p)
    hits = []
    for i in range(d.page_count):
        t = d[i].get_text().lower()
        if "noise" in t:
            hits.append(i)
    print(Path(p).name, "pages:", d.page_count, "noise on (0-based):", hits)
    for i in hits:
        fn = out / f"{Path(p).stem}_p{i + 1}.png"
        d[i].get_pixmap(dpi=160).save(fn)
        print("  rendered", fn.name)
