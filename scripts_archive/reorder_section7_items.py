"""One-off edit of the note: moves item 9 of Section 7 (design C), which was inserted before
item 8, to follow item 8.  Nothing is written unless both items are found once, adjacent.

Usage: python reorder_section7_items.py ../HV_piezo_amplifier.md
"""
import sys

path = sys.argv[1]
with open(path, "rb") as fh:
    lines = fh.read().decode("utf-8").split("\n")
i9 = [k for k, ln in enumerate(lines) if ln.startswith("9. **Design C**")]
i8 = [k for k, ln in enumerate(lines) if ln.startswith("8. **The bridge's inverting side**")]
if len(i9) != 1 or len(i8) != 1 or i8[0] != i9[0] + 1:
    sys.exit(f"unexpected positions {i9} {i8}; nothing written")
k = i9[0]
lines[k], lines[k + 1] = lines[k + 1], lines[k]
with open(path, "wb") as fh:
    fh.write("\n".join(lines).encode("utf-8"))
print("item 9 now follows item 8")
