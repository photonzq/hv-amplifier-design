import pymupdf, sys, glob, os, re
src=sys.argv[1]; out=sys.argv[2]
os.makedirs(out,exist_ok=True)
for f in sorted(glob.glob(src+'/*.pdf')):
    try: d=pymupdf.open(f)
    except Exception as e: continue
    b=os.path.splitext(os.path.basename(f))[0]
    with open(os.path.join(out,b+'.txt'),'w',encoding='utf-8') as o:
        for i,p in enumerate(d):
            o.write(f'\n=====PAGE {i+1}=====\n'+p.get_text())
    print(b,d.page_count)
