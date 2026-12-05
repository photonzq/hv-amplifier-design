"""Parse every math span between two headings of a Markdown note with latex2mathml.
Usage: python mathml_check_section.py <note.md> <start heading> <end heading>"""
import re
import sys

from latex2mathml.converter import convert

s = open(sys.argv[1], encoding="utf-8").read()
a, b = s.index(sys.argv[2]), s.index(sys.argv[3])
t = s[a:b]
blocks = re.findall(r"\n\$\$\n(.*?)\n\$\$\n", t, re.S)
rest = re.sub(r"\n\$\$\n.*?\n\$\$\n", "\n", t, flags=re.S)
inline = re.findall(r"\$([^$\n]+)\$", rest)
fails = 0
for x in blocks + inline:
    y = re.sub(r"\\tag\{[^}]*\}", "", x)
    try:
        convert(y)
    except Exception as e:  # noqa: BLE001
        fails += 1
        print("FAIL", x[:90], e)
print("display", len(blocks), "inline", len(inline), "failures", fails)
