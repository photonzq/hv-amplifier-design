"""One-off edit of the note's figure layout for the PDF and web page, for readability:

- tall figures, drawn about 6.5 in wide with a height of at least 0.9 times their width, are shown at 60 % of the
  text width, centred: the image line gets the class {.tall};
- small figures, single panels drawn about 4.3 in wide, float to the right at 52 % of the text width with their
  caption, and the text wraps around them: the image and its caption go into a fenced div of class "side",
  with a blank line before the closing fence so that pandoc keeps the caption a paragraph (the build anchors
  figures from caption paragraphs);
- a style block at the end of the note defines both classes and keeps headings, tables, display equations and
  full-width images clear of a floating figure.

The build (pandoc with fenced divs and attributes, then headless Chrome) reads both; the figure checks and the
renumbering scripts still find "![Figure N]" and "*Figure N." at the start of their lines.  Figure sizes come from
the PNG files (pixels over the stored dpi, 600 if none).

Usage: python figure_layout.py <note.md>
"""
import re
import sys
from pathlib import Path

from PIL import Image

TALL_RATIO = 0.9
SMALL_WIDTH_IN = 4.5
STYLE = """
<style>
img.tall { width: 60%; }
div.side { float: right; width: 52%; margin: 0.15em 0 0.8em 1.4em; break-inside: avoid; }
div.side img { width: 100%; margin: 0 0 0.3em 0; }
div.side p { margin: 0.2em 0; }
img, table, .eqn, h1, h2, h3, h4 { clear: both; }
</style>
"""


def main(path):
    p = Path(path)
    lines = p.read_text(encoding="utf-8").split("\n")
    assert "<style>" not in "\n".join(lines), "layout already applied"
    out, i, n_side, n_tall = [], 0, [], []
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^!\[Figure (\d+)\]\(([^)]+)\)$", line)
        if not m:
            out.append(line)
            i += 1
            continue
        num, fig = m.group(1), m.group(2)
        im = Image.open(p.parent / fig)
        dpi = im.info.get("dpi", (600, 600))[0]
        w_in, ratio = im.size[0] / dpi, im.size[1] / im.size[0]
        if w_in <= SMALL_WIDTH_IN:
            assert out and out[-1] == "", f"Figure {num}: no blank line before the image"
            assert lines[i + 1] == "" and lines[i + 2].startswith(f"*Figure {num}. "), f"Figure {num}: caption not found"
            assert lines[i + 3] == "", f"Figure {num}: caption is not a single paragraph line"
            out += ["::: side", line, "", lines[i + 2], "", ":::"]
            n_side.append(num)
            i += 3
        elif ratio >= TALL_RATIO:
            out.append(line + "{.tall}")
            n_tall.append(num)
            i += 1
        else:
            out.append(line)
            i += 1
    text = "\n".join(out).rstrip("\n") + "\n" + STYLE
    p.write_text(text, encoding="utf-8", newline="\n")
    print(f"side figures ({len(n_side)}): {', '.join(n_side)}")
    print(f"tall figures at 60 % ({len(n_tall)}): {', '.join(n_tall)}")


if __name__ == "__main__":
    main(sys.argv[1])
