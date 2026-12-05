"""Prints the visible text of HTML help pages (for example pages extracted from a .chm help file
with 7-Zip), one page after another, so that the solvers' documentation can be read in a console.

Usage: python html_to_text.py <page.htm> [more pages ...]
"""
import html
import re
import sys
from pathlib import Path


def text_of(path):
    raw = Path(path).read_bytes().decode("utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</h\d>|</li>|</div>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    lines = [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in raw.split("\n")]
    out, blank = [], False
    for ln in lines:
        if ln:
            out.append(ln)
            blank = False
        elif not blank:
            out.append("")
            blank = True
    return "\n".join(out).strip()


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for p in args:
        print(f"===== {Path(p).name}")
        print(text_of(p))
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
