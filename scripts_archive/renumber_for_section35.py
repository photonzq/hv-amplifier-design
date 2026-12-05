"""One-off edit of the note before Section 3.5 is inserted: shifts the note's own figure numbers
5-14 to 6-15 and equation numbers 21-24 to 28-31, so that the new section can carry Figure 5 and
Eqs. (21)-(27).  External references written as "Fig. N" (data sheets, papers) are not touched.
Each substitution is counted against the number of occurrences found beforehand, and nothing is
written unless every count matches.

Usage: python renumber_for_section35.py ../HV_piezo_amplifier.md
"""
import re
import sys

path = sys.argv[1]
with open(path, "rb") as fh:
    text = fh.read().decode("utf-8")

counts = {}


def fig(m):
    n = int(m.group(1))
    counts["figure"] = counts.get("figure", 0) + (1 if n >= 5 else 0)
    return f"Figure {n + 1}" if n >= 5 else m.group(0)


def eq_tag(m):
    counts["tag"] = counts.get("tag", 0) + 1
    return "\\tag{%d}" % (int(m.group(1)) + 7)


def eq_ref(m):
    counts["eqref"] = counts.get("eqref", 0) + 1
    return "Eq. (%d)" % (int(m.group(1)) + 7)


new = re.sub(r"(?<![\w.])Figure (\d+)", fig, text)
plural = [("Figures 5–8", "Figures 6–9"), ("Figures 1–4, 9, 11 and 13", "Figures 1–4, 10, 12 and 14"),
          ("Figures 1–14", "Figures 1–15")]
for old, rep in plural:
    if new.count(old) != 1:
        sys.exit(f"expected one '{old}', found {new.count(old)}; nothing written")
    new = new.replace(old, rep)
new = re.sub(r"\\tag\{(2[1-4])\}", eq_tag, new)
new = re.sub(r"Eq\. \((2[1-4])\)", eq_ref, new)
expected = {"figure": 26, "tag": 4, "eqref": 3}
if counts != expected:
    sys.exit(f"counts {counts} differ from {expected}; nothing written")
if re.search(r"Eqs?\.? ?\(?2[1-4]\)?[^0-9]", re.sub(r"Eq\. \((2[8-9]|3[01])\)", "", new)):
    print("note: other forms of Eqs. 21-24 remain; check by hand")
with open(path, "wb") as fh:
    fh.write(new.encode("utf-8"))
print("renumbered:", counts, "plus the three plural figure lists")
