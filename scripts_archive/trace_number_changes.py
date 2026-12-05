"""Trace which paragraphs carry a change in the multiset of prose numbers.

Usage: python trace_number_changes.py <before.md> <after.md>

Paragraphs are aligned with difflib; for every changed block the numbers that
appear outside math and code are compared, and blocks whose number multisets
differ are printed with both versions.
"""
import difflib
import re
import sys
from collections import Counter

MATH_DISPLAY = re.compile(r"\$\$.*?\$\$", re.S)
MATH_INLINE = re.compile(r"\$[^$\n]+\$")
CODE = re.compile(r"`[^`\n]+`")
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)?")


def prose_numbers(text):
    text = MATH_DISPLAY.sub(" ", text)
    text = MATH_INLINE.sub(" ", text)
    text = CODE.sub(" ", text)
    return Counter(NUM.findall(text))


def paragraphs(path):
    text = open(path, encoding="utf-8").read()
    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


def main():
    a = paragraphs(sys.argv[1])
    b = paragraphs(sys.argv[2])
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        old = "\n\n".join(a[i1:i2])
        new = "\n\n".join(b[j1:j2])
        na, nb = prose_numbers(old), prose_numbers(new)
        if na == nb:
            continue
        lost = na - nb
        added = nb - na
        print("=" * 100)
        print("lost:", dict(lost), " added:", dict(added))
        print("--- before")
        print(old[:3000])
        print("--- after")
        print(new[:3000])


if __name__ == "__main__":
    main()
