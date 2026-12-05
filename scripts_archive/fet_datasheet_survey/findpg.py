import pymupdf, sys, os, re
f=sys.argv[1]; out=sys.argv[2]; kws=sys.argv[3:]
d=pymupdf.open(f); b=os.path.splitext(os.path.basename(f))[0]
hit=[]
for i,p in enumerate(d):
    t=p.get_text().lower()
    if any(k.lower() in t for k in kws): hit.append(i)
print(b, 'pages', d.page_count, 'hit', [h+1 for h in hit])
for i in hit:
    d[i].get_pixmap(dpi=160).save(os.path.join(out,f'{b}_p{i+1}.png'))
