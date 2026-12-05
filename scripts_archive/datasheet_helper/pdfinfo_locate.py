"""Print page count, metadata and a short per-page text index for PDFs.

Usage: pdfinfo_locate.py <pdf> [<pdf> ...] [--kw word1,word2,...] [--chars N]
Text extraction is used only to locate pages worth rendering.
"""
import sys
import pymupdf

args = sys.argv[1:]
kws = []
nchars = 160
if "--kw" in args:
    i = args.index("--kw")
    kws = [k.strip().lower() for k in args[i + 1].split(",") if k.strip()]
    del args[i:i + 2]
if "--chars" in args:
    i = args.index("--chars")
    nchars = int(args[i + 1])
    del args[i:i + 2]

for pdf in args:
    d = pymupdf.open(pdf)
    md = d.metadata or {}
    print("=" * 80)
    print(pdf)
    print("pages:", d.page_count, "| title:", md.get("title"), "| created:",
          md.get("creationDate"), "| modified:", md.get("modDate"))
    for pno in range(d.page_count):
        t = d[pno].get_text()
        flat = " ".join(t.split())
        line = f"  p{pno + 1}: {flat[:nchars]}"
        if kws:
            hits = [k for k in kws if k in flat.lower()]
            line += f"  | hits: {hits}"
        print(line)
