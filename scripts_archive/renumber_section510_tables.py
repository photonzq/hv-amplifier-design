"""One-off edit of the note: Section 5.10's tables renumbered in reading order after the gain-
allocation table was inserted before the others (old 11 -> 9, old 9 -> 10, old 10 -> 11), in one
pass so that no number is shifted twice.  Nothing is written unless the counts match.

Usage: python renumber_section510_tables.py ../HV_piezo_amplifier.md
"""
import re
import sys

path = sys.argv[1]
with open(path, "rb") as fh:
    text = fh.read().decode("utf-8")
MAP = {"11": "9", "9": "10", "10": "11"}
count = {"9": 0, "10": 0, "11": 0}


def sub(m):
    count[m.group(1)] += 1
    return f"Table {MAP[m.group(1)]}"


new = re.sub(r"Table (9|10|11)\b", sub, text)
if count != {"9": 1, "10": 4, "11": 4}:
    sys.exit(f"counts {count}; nothing written")
with open(path, "wb") as fh:
    fh.write(new.encode("utf-8"))
print("renumbered", count)
