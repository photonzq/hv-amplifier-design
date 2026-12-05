"""One-off fix: a backslash lost on its way through the shell had turned "g_m\\tau_F" in the
scripts index into "g_m" + TAB + "au_F"; this puts the backslash back.

Usage: python fix_readme_tab.py <path to scripts/README.md>
"""
import sys
from pathlib import Path

p = Path(sys.argv[1])
t = p.read_text(encoding="utf-8")
bad = "g_m" + chr(9) + "au_F"
good = "g_m" + chr(92) + "tau_F"
assert t.count(bad) == 1, t.count(bad)
p.write_text(t.replace(bad, good), encoding="utf-8", newline="\n")
print("fixed")
