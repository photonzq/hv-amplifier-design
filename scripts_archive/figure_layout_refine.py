"""One-off edit after figure_layout.py: a small figure floats beside the text only where enough text follows it.

A floating figure needs text beside it for its whole height.  At 52 % of the text width a 4.32 in panel of height
ratio r stands about 0.52 x 6.7 in x r + 0.9 in (caption) tall, and the column beside it holds about 300 characters
per inch of height.  A small figure keeps floating (class "side") if the plain text after it, up to the next
heading, table, display equation, image or caption, holds at least 80 % of that.  Two small figures with nothing
between them sit side by side (an outer div "pair" with two divs "half"); the remaining small figures are centred at
65 % of the text width with their caption (div "narrow").  The style block at the end of the note gains the three
new classes.

Result for this note: side 6, 13, 15, 17, 20, 23, 35, 42, 43; pairs (7, 8) and (9, 10); narrow 5, 11, 21, 24.

Usage: python figure_layout_refine.py <note.md>
"""
import re
import sys
from pathlib import Path

from PIL import Image

STYLE_OLD = """div.side img { width: 100%; margin: 0 0 0.3em 0; }
div.side p { margin: 0.2em 0; }
img, table, .eqn, h1, h2, h3, h4 { clear: both; }
"""
STYLE_NEW = """div.side img, div.half img, div.narrow img { width: 100%; margin: 0 0 0.3em 0; }
div.side p, div.half p, div.narrow p { margin: 0.2em 0; }
div.pair { display: flex; justify-content: space-between; align-items: flex-start; break-inside: avoid; }
div.half { width: 48%; }
div.narrow { width: 65%; margin: 0.6em auto; break-inside: avoid; }
img, table, .eqn, h1, h2, h3, h4, div.pair, div.narrow { clear: both; }
"""
CLEARING = ("#", "|", "$$", "![", ":::", "*Table", "*Figure")


def blocks(lines):
    """Positions of the side blocks: (start, end) with lines[start] == '::: side' and lines[end] == ':::'."""
    out, i = [], 0
    while i < len(lines):
        if lines[i] == "::: side":
            j = i + 1
            while lines[j] != ":::":
                j += 1
            out.append((i, j))
            i = j
        i += 1
    return out


def main(path):
    p = Path(path)
    lines = p.read_text(encoding="utf-8").split("\n")
    found = blocks(lines)
    info = {}
    for a, b in found:
        num = re.match(r"!\[Figure (\d+)\]\(([^)]+)\)", lines[a + 1])
        im = Image.open(p.parent / num.group(2))
        ratio = im.size[1] / im.size[0]
        k, chars = b + 1, 0
        while k < len(lines) and not lines[k].startswith(CLEARING):
            chars += len(lines[k])
            k += 1
        nxt_side = k < len(lines) and lines[k] == "::: side" and all(x == "" for x in lines[b + 1:k])
        need = 300 * (0.52 * 6.7 * ratio + 0.9)
        info[a] = dict(num=num.group(1), end=b, chars=chars, need=need, next_side=nxt_side, next_at=k)
    # pairs: a small figure directly followed by another, both not yet paired
    kind, paired = {}, set()
    starts = [a for a, _ in found]
    for idx, a in enumerate(starts):
        if a in paired:
            continue
        d = info[a]
        if d["next_side"] and d["next_at"] in info and d["next_at"] not in paired:
            kind[a], kind[d["next_at"]] = "pair1", "pair2"
            paired |= {a, d["next_at"]}
        elif d["chars"] >= 0.8 * d["need"]:
            kind[a] = "side"
        else:
            kind[a] = "narrow"
    # rewrite from the end so that earlier positions stay valid
    for a in sorted(kind, reverse=True):
        b = info[a]["end"]
        k = kind[a]
        if k == "narrow":
            lines[a] = "::: narrow"
        elif k == "pair2":
            lines[a] = "::: half"
            lines.insert(b + 1, "::::")
        elif k == "pair1":
            lines[a] = "::: half"
            lines.insert(a, ":::: pair")
    text = "\n".join(lines)
    assert text.count(STYLE_OLD) == 1
    text = text.replace(STYLE_OLD, STYLE_NEW)
    p.write_text(text, encoding="utf-8", newline="\n")
    for a in starts:
        d = info[a]
        print(f"Figure {d['num']:>2}: {kind[a]:6s} text after {d['chars']:5d} chars, needs {d['need']:5.0f}")


if __name__ == "__main__":
    main(sys.argv[1])
