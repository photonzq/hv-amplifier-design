"""Print the pages of a PDF whose text contains each keyword.  Usage: python locate_pages.py <pdf> <kw> [<kw> ...]"""
import sys
import pymupdf
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = pymupdf.open(sys.argv[1])
print(sys.argv[1].split("/")[-1], d.page_count, "pages; first page text:", d[0].get_text()[:300].replace("\n", " | "))
for kw in sys.argv[2:]:
    hits = [i + 1 for i in range(d.page_count) if kw.lower() in d[i].get_text().lower()]
    print(f"  '{kw}': pages {hits[:30]}")
