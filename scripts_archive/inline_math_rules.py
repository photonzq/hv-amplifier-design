"""The strict previewers' rules for inline math between two headings of a Markdown note: no space just inside a `$`,
no digit right after a closing `$`, no letter or digit glued before an opening `$`, and no `|` inside math in a table
row.  Display blocks ($$ on their own lines) are skipped.  Prints every offending span with its line.

Usage: python inline_math_rules.py <note.md> <start heading> <end heading>
"""
import re
import sys


def main(path, start, end):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    s = open(path, encoding="utf-8").read()
    a, b = s.index(start), s.index(end)
    t = re.sub(r"\n\$\$\n.*?\n\$\$\n", "\n", s[a:b], flags=re.S)
    bad = 0
    for line in t.split("\n"):
        spans = list(re.finditer(r"\$([^$]+)\$", line))
        for m in spans:
            body, i, j = m.group(1), m.start(), m.end()
            problems = []
            if body != body.strip():
                problems.append("space inside")
            if j < len(line) and line[j].isdigit():
                problems.append("digit after closing $")
            if i > 0 and line[i - 1].isalnum():
                problems.append("glued before opening $")
            if line.lstrip().startswith("|") and "|" in body:
                problems.append("| inside math in a table row")
            if problems:
                bad += 1
                print(f"{', '.join(problems)}: ...{line[max(0, i - 30):j + 30]}...")
    print("inline spans checked; problems:", bad)


if __name__ == "__main__":
    main(*sys.argv[1:4])
