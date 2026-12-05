import pymupdf, sys, os
src, out, pages = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv)>3 else 'all'
d = pymupdf.open(src)
print(os.path.basename(src), 'pages', d.page_count)
idx = range(d.page_count) if pages=='all' else [int(p)-1 for p in pages.split(',')]
base = os.path.splitext(os.path.basename(src))[0]
for i in idx:
    if i < d.page_count:
        d[i].get_pixmap(dpi=160).save(os.path.join(out, f'{base}_p{i+1}.png'))
if pages=='txt':
    pass
