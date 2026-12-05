"""Ruler aid for coloured chart traces: list y-runs of pixels near a target colour in one column.

Usage: color_probe.py <png> <x> <R> <G> <B> [tol]
"""
import sys
from PIL import Image

img = Image.open(sys.argv[1]).convert("RGB")
x = int(sys.argv[2])
target = tuple(int(v) for v in sys.argv[3:6])
tol = int(sys.argv[6]) if len(sys.argv) > 6 else 60
W, H = img.size
px = img.load()
hits = [y for y in range(H) if sum(abs(px[x, y][i] - target[i]) for i in range(3)) < tol]
runs, start, prev = [], None, None
for y in hits:
    if start is None:
        start = prev = y
    elif y == prev + 1:
        prev = y
    else:
        runs.append((start, prev))
        start = prev = y
if start is not None:
    runs.append((start, prev))
print("col", x, "target", target, "runs", runs)
