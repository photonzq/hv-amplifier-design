"""Locate pages containing given keywords (for choosing pages to render only).

usage: python locate.py <pdf> <kw1> [kw2 ...]
"""
import sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

pdf = sys.argv[1]
kws = sys.argv[2:]
d = pymupdf.open(pdf)
for i in range(d.page_count):
    t = d[i].get_text()
    hits = [k for k in kws if k.lower() in t.lower()]
    first = " | ".join(line.strip() for line in t.splitlines()[:3])
    print(f"p{i + 1}: hits={hits}  first: {first[:110]}")
