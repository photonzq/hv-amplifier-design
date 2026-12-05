import pymupdf, sys
f,page,x0,y0,x1,y1,out=sys.argv[1],int(sys.argv[2]),*map(float,sys.argv[3:7]),sys.argv[7]
dpi=int(sys.argv[8]) if len(sys.argv)>8 else 300
d=pymupdf.open(f); p=d[page-1]
# coords given as fractions of page width/height
r=p.rect
clip=pymupdf.Rect(r.x0+x0*r.width, r.y0+y0*r.height, r.x0+x1*r.width, r.y0+y1*r.height)
p.get_pixmap(dpi=dpi,clip=clip).save(out)
