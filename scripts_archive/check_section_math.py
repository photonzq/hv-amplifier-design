"""Math delimiters in a range of a Markdown note: display blocks, tags, lines with an odd number of
dollar signs outside display blocks, and any \\( \\[ delimiters.
Usage: python check_new_sections_math.py <note.md> <start heading> <end heading>"""
import re
import sys

s = open(sys.argv[1], encoding="utf-8").read()
a, b = s.index(sys.argv[2]), s.index(sys.argv[3])
t = s[a:b]
blocks = re.findall(r"\n\$\$\n(.*?)\n\$\$\n", t, re.S)
print("display blocks", len(blocks), "tags", re.findall(r"\\tag\{(\d+)\}", t))
rest = re.sub(r"\n\$\$\n.*?\n\$\$\n", "\n", t, flags=re.S)
bad = 0
for line in rest.split("\n"):
    if line.count("$") % 2:
        bad += 1
        print("odd $ in line:", line[:160])
print("odd-dollar lines", bad, "| \\( or \\[ delimiters", len(re.findall(r"\\\(|\\\[", t)))
print("words", len(t.split()))
