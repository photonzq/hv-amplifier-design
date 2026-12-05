"""Check that a language edit of the note (or of one part of it) kept every fact-bearing token.

Compares a file before and after an edit and reports, for each kind of token, what was lost and what
was added: equation tags, display and inline mathematics, inline code (file names), numbers, cross-
references (Eq., Table, Figure, Section), URLs, headings and table rows. A language pass should leave
all of them unchanged, apart from numbers a rephrasing writes out in words.

Usage: python check_language_pass.py <before.md> <after.md>
"""
import re
import sys
from collections import Counter

DISPLAY = re.compile(r"\$\$(.+?)\$\$", re.S)
INLINE = re.compile(r"(?<![\\$])\$(?!\$)([^$\n]+?)(?<![\\$])\$(?!\$)")
CODE = re.compile(r"`([^`\n]+)`")
TAG = re.compile(r"\\tag\{([^}]+)\}")
URL = re.compile(r"https?://[^\s)>\]|]+")
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")
XREF = re.compile(r"\b(?:Eqs?\.\s*\(?[\dA-Z.]+[a-z]?\)?(?:\s*(?:–|-|,|and|or|to)\s*\(?[\dA-Z.]+[a-z]?\)?)*"
                  r"|Tables?\s+[A-G]?\d*(?:\.\d+)?[a-z]?(?:\s*(?:–|,|and|or)\s*[A-G]?\d+)*"
                  r"|Figures?\s+\d+(?:\s*(?:–|,|and|or)\s*\d+)*"
                  r"|Sections?\s+\d+(?:\.\d+)*(?:\s*(?:–|,|and|or)\s*\d+(?:\.\d+)*)*)")


def tokens(text):
    no_display = DISPLAY.sub(" ", text)
    no_math = INLINE.sub(" ", no_display)
    plain = CODE.sub(" ", URL.sub(" ", no_math))
    lines = text.split("\n")
    return {
        "equation tags": Counter(TAG.findall(text)),
        "display math": Counter(m.strip() for m in DISPLAY.findall(text)),
        "inline math": Counter(INLINE.findall(no_display)),
        "inline code": Counter(CODE.findall(no_math)),
        "URLs": Counter(URL.findall(text)),
        "numbers in prose": Counter(NUM.findall(plain)),
        "cross-references": Counter(" ".join(x.split()) for x in XREF.findall(no_math)),
        "headings": Counter(ln.strip() for ln in lines if ln.startswith("#")),
        "table rows": Counter(ln.strip() for ln in lines if ln.startswith("|")),
    }


def main(before, after):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = tokens(open(before, encoding="utf-8").read())
    b = tokens(open(after, encoding="utf-8").read())
    clean = True
    for kind in a:
        lost, added = a[kind] - b[kind], b[kind] - a[kind]
        if not lost and not added:
            print(f"{kind}: unchanged ({sum(a[kind].values())})")
            continue
        clean = False
        print(f"{kind}: {sum(lost.values())} lost, {sum(added.values())} added")
        for tok, n in list(lost.items())[:40]:
            print(f"   - {n} x {tok[:160]}")
        for tok, n in list(added.items())[:40]:
            print(f"   + {n} x {tok[:160]}")
    print("ALL UNCHANGED" if clean else "DIFFERENCES ABOVE")


if __name__ == "__main__":
    main(*sys.argv[1:3])
