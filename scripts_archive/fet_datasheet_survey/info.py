import pymupdf, sys, glob, os, re
for f in sorted(glob.glob(sys.argv[1]+'/*.pdf')):
    try:
        d=pymupdf.open(f)
    except Exception as e:
        print(os.path.basename(f),'ERR',e); continue
    t=d[0].get_text().replace('\n',' ')[:110]
    print(os.path.basename(f), d.page_count, '|', t)
