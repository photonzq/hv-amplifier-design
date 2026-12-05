import sys, io, re, pymupdf
# usage: pdf_find.py <pdf> kw1 kw2 ...   -> prints page numbers (1-based) with hit counts and short contexts
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
pdf = sys.argv[1]
kws = sys.argv[2:]
d = pymupdf.open(pdf)
print(pdf, 'pages', d.page_count)
for i in range(d.page_count):
    t = d[i].get_text()
    t1 = re.sub(r'\s+', ' ', t)
    hits = []
    for kw in kws:
        for m in re.finditer(re.escape(kw), t1, flags=re.I):
            hits.append((kw, t1[max(0, m.start() - 90): m.end() + 90]))
    if hits:
        print('--- page', i + 1, 'hits', len(hits))
        for kw, ctx in hits[:6]:
            print('   [%s] ...%s...' % (kw, ctx))
