"""Ruler aid for reading a chart image by eye.

Usage:
  grid_probe.py <png> lines [thresh]          -> x of mostly-dark columns, y of mostly-dark rows
  grid_probe.py <png> col <x> [y0 y1]         -> dark runs (y ranges) in column x
  grid_probe.py <png> row <y> [x0 x1]         -> dark runs (x ranges) in row y
Pixels with gray level < 128 count as dark.
"""
import sys
from PIL import Image

img = Image.open(sys.argv[1]).convert("L")
W, H = img.size
px = img.load()
mode = sys.argv[2]


def runs(vals):
    out, start = [], None
    for i, v in vals:
        if v and start is None:
            start = i
            prev = i
        elif v and start is not None:
            if i != prev + 1:
                out.append((start, prev))
                start = i
            prev = i
        elif not v and start is not None:
            out.append((start, prev))
            start = None
    if start is not None:
        out.append((start, prev))
    return out


if mode == "lines":
    th = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
    cols = [(x, sum(px[x, y] < 128 for y in range(H)) / H > th) for x in range(W)]
    rows = [(y, sum(px[x, y] < 128 for x in range(W)) / W > th) for y in range(H)]
    print("size", W, H)
    print("dark columns:", runs(cols))
    print("dark rows:", runs(rows))
elif mode == "col":
    x = int(sys.argv[3])
    y0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    y1 = int(sys.argv[5]) if len(sys.argv) > 5 else H - 1
    print("col", x, "dark runs:", runs([(y, px[x, y] < 128) for y in range(y0, y1 + 1)]))
elif mode == "row":
    y = int(sys.argv[3])
    x0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    x1 = int(sys.argv[5]) if len(sys.argv) > 5 else W - 1
    print("row", y, "dark runs:", runs([(x, px[x, y] < 128) for x in range(x0, x1 + 1)]))
