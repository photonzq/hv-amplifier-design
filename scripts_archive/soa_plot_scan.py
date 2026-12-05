"""Check of the MJE15034's digitised DC safe-operating line against its data-sheet plot (onsemi, Fig. 2, p. 2): renders
the plot at 600 dpi and scans pixel columns at chosen collector-emitter voltages for the two thick lines (DC and
100 ms), converting their centres to current with the axes read off the render (1 V at x = 115 px, 570 px per decade;
10 A at y = 72 px, 401 px per decade, for the clip used here).  Used for Section 5.19's DC hold: it gives 35 mA at
220 V and 31 mA at 233 V, against 35.8 mA and 31.3 mA from make_figures.soa_line (the line of Figure 27).

Usage: python soa_plot_scan.py <MJE15034 data sheet PDF> <output folder>
"""
import sys
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image


def main(pdf, out_dir):
    out = Path(out_dir) / "mje_fig2_600dpi.png"
    page = pymupdf.open(pdf)[1]
    r = page.rect
    clip = pymupdf.Rect(r.width * 0.53, r.height * 0.41, r.width * 0.92, r.height * 0.63)
    page.get_pixmap(dpi=600, clip=clip).save(out)
    a = np.array(Image.open(out).convert("L"))

    def v2px(v):
        return 115 + 570 * np.log10(v)

    def px2i(y):
        return 10 ** (1 - (y - 72) / 401.0)

    for v in (150, 164, 220, 233, 250, 300):
        x = int(round(v2px(v)))
        col = a[:, x - 1:x + 2].min(axis=1)
        dark = np.where(col < 90)[0]
        runs, start = [], None
        for i in range(len(dark)):
            if start is None:
                start = dark[i]
            if i == len(dark) - 1 or dark[i + 1] != dark[i] + 1:
                runs.append((start, dark[i]))
                start = None
        thick = [(s, e) for s, e in runs if e - s >= 5 and 80 < s and e < 1270]
        print(f"{v} V: line centres at {[round(px2i((s + e) / 2), 4) for s, e in thick]} A (upper: 100 ms, lower: DC)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
