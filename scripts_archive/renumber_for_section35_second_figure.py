"""One-off edit of the note, run after renumber_for_section35.py: shifts the note's own figure
numbers 6-15 to 7-16, so that Section 3.5 can carry two figures (5 and 6).  External references
written as "Fig. N" are not touched.  Nothing is written unless every count matches.

Usage: python renumber_for_section35_second_figure.py ../HV_piezo_amplifier.md
"""
import re
import sys

path = sys.argv[1]
with open(path, "rb") as fh:
    text = fh.read().decode("utf-8")
n_shift = 0


def fig(m):
    global n_shift
    n = int(m.group(1))
    if n >= 6:
        n_shift += 1
        return f"Figure {n + 1}"
    return m.group(0)


new = re.sub(r"(?<![\w.])Figure (\d+)", fig, text)
plural = [("Figures 6–9", "Figures 7–10"), ("Figures 1–4, 10, 12 and 14", "Figures 1–4, 11, 13 and 15"),
          ("Figures 1–15", "Figures 1–16")]
for old, rep in plural:
    if new.count(old) != 1:
        sys.exit(f"expected one '{old}', found {new.count(old)}; nothing written")
    new = new.replace(old, rep)
if n_shift != 26:
    sys.exit(f"{n_shift} singular references shifted, expected 26; nothing written")
with open(path, "wb") as fh:
    fh.write(new.encode("utf-8"))
print(f"shifted {n_shift} singular references and three plural lists")
