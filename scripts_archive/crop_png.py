"""Crops a region of a PNG, given as fractions of its width and height, for close inspection of
a rendered schematic.

Usage: python crop_png.py in.png out.png x0 y0 x1 y1      (fractions from the top left)
"""
import sys

from PIL import Image


def main():
    src, dst = sys.argv[1], sys.argv[2]
    x0, y0, x1, y1 = map(float, sys.argv[3:7])
    im = Image.open(src)
    w, h = im.size
    im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))).save(dst)
    print(im.size, "->", (int((x1 - x0) * w), int((y1 - y0) * h)))


if __name__ == "__main__":
    main()
